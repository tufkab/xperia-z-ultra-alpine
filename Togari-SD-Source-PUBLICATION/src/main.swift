import AppKit
import CoreGraphics

let white = NSColor.white
func rgb(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat)->NSColor { NSColor(srgbRed:r/255,green:g/255,blue:b/255,alpha:1) }
let mint = rgb(112,228,201)
let muted = rgb(165,188,200)

let codeMap: [UInt16:Int] = {
    var table: [UInt16:Int] = [36:0xff0d,48:0xff09,49:32,51:0xff08,53:0xff1b,76:0xff0d,114:0xff63,115:0xff50,116:0xff55,117:0xffff,119:0xff57,121:0xff56,123:0xff51,124:0xff53,125:0xff54,126:0xff52]
    let rows:[([UInt16],String)] = [
        ([50,18,19,20,21,23,22,26,28,25,29,27,24],"\u{60}1234567890-="),
        ([12,13,14,15,17,16,32,34,31,35,33,30,42],"qwertyuiop[]\\"),
        ([0,1,2,3,5,4,38,40,37,41,39],"asdfghjkl;'"),
        ([6,7,8,9,11,45,46,43,47,44],"zxcvbnm,./"),
        ([82,83,84,85,86,87,88,89,91,92,65,67,69,75,78,81],"0123456789.*+/-=")]
    for (codes,chars) in rows { for (k,c) in zip(codes,chars.utf8) { table[k]=Int(c) } }
    for (i,k) in [122,120,99,118,96,97,98,100,101,109,103,111].enumerated() { table[UInt16(k)] = 0xffbe+i }
    return table
}()
class Pad:NSView {
    var online=false, busy=false
    var message="Click the pad to connect"
    var handleClick:(()->Void)?
    override var isFlipped:Bool { true }
    override var acceptsFirstResponder:Bool { true }
    let pad=NSRect(x:24,y:69,width:458,height:186)
    override func mouseDown(with e:NSEvent){
        if pad.contains(convert(e.locationInWindow,from:nil)) {handleClick?()}
    }
    override func draw(_ r:NSRect) {
        rgb(17,30,42).setFill();bounds.fill()
        func box(_ r:CGRect,_ color:NSColor,_ radius:CGFloat) {
            color.setFill();NSBezierPath(roundedRect:r,xRadius:radius,yRadius:radius).fill()
        }
        func title(_ s:String,_ x:CGFloat,_ y:CGFloat,_ pt:CGFloat,_ col:NSColor,_ weight:NSFont.Weight = .regular,center:Bool=false) {
            let attr:[NSAttributedString.Key:Any] = [.font:NSFont.systemFont(ofSize:pt,weight:weight),.foregroundColor:col]
            let t=NSAttributedString(string:s,attributes:attr)
            t.draw(at:NSPoint(x:center ? x-t.size().width/2:x,y:y))
        }
        title("Togari Remote",25,21,21,white,.semibold)
        let c = online ? mint : (busy ? NSColor.systemYellow : muted)
        box(CGRect(x:362,y:20,width:119,height:28),c.withAlphaComponent(0.11),14)
        box(CGRect(x:376,y:31,width:7,height:7),c,3.5)
        title(online ? "Connected" : busy ? "Connecting" : "USB serial",391,26,12,c,.semibold)
        box(pad,online ? rgb(27,75,78) : rgb(32,51,65),17)
        for x in stride(from:44,through:466,by:14) {for y in stride(from:89,through:236,by:14) {
            if y>100 && y<219 && x>70 && x<438 { continue }
            box(CGRect(x:x,y:y,width:2,height:2),white.withAlphaComponent(0.13),1)
        }}
        let sym = NSImage(systemSymbolName:online ? "cursorarrow.motionlines" : "rectangle.and.hand.point.up.left", accessibilityDescription:nil)?.withSymbolConfiguration(.init(pointSize:28,weight:.medium))
        if let img=sym {
            let rect=CGRect(x:253-img.size.width/2,y:110,width:img.size.width,height:img.size.height)
            NSGraphicsContext.saveGraphicsState()
            img.draw(in:rect,from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:nil)
            NSGraphicsContext.restoreGraphicsState()
        }
        title(online ? "Controlling Xperia" : busy ? "Waiting for approval" : "Use keyboard and trackpad",253,151,18,white,.semibold,center:true)
        title(message,253,180,13,mint,.medium,center:true)
        title("⌘  →  Ctrl      ⌥  →  Alt      Two fingers to scroll",25,276,13,muted,.medium)
        box(CGRect(x:375,y:270,width:107,height:29),white.withAlphaComponent(0.085),7)
        title("Esc   Release",428,276,13,white,.medium,center:true)
    }
}
final class Control:NSObject,NSApplicationDelegate,NSWindowDelegate {
    let pad=Pad(frame:NSRect(x:0,y:0,width:506,height:319))
    var win:NSWindow!, task:Process?, writer:FileHandle?, monitor:Any?
    var held=Set<Int>(), locked=false
    var dx=0.0,dy=0.0,sx=0.0,sy=0.0
    var report="", lastMove=0.0
    func show(_ s:String) {pad.message=s;pad.needsDisplay=true}
    func applicationDidFinishLaunching(_ n:Notification){
        signal(SIGPIPE,SIG_IGN)
        win=NSWindow(contentRect:pad.bounds,styleMask:[.titled,.closable,.miniaturizable],backing:.buffered,defer:false)
        win.title="Togari Remote";win.titlebarAppearsTransparent=true
        win.appearance=NSAppearance(named:.darkAqua);win.backgroundColor=rgb(17,30,42)
        win.contentView=pad;win.delegate=self;win.isReleasedWhenClosed=false
        win.acceptsMouseMovedEvents=true;win.center();win.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps:true)
        pad.handleClick={ [weak self] in self?.connect() }
        monitor=NSEvent.addLocalMonitorForEvents(matching:[.keyDown,.keyUp,.flagsChanged,.mouseMoved,.leftMouseDragged,.rightMouseDragged,.otherMouseDragged,.leftMouseDown,.leftMouseUp,.rightMouseDown,.rightMouseUp,.otherMouseDown,.otherMouseUp,.scrollWheel]) { [weak self] e in
            guard let s=self, s.win.isKeyWindow else {return e}
            if e.type == .keyDown && e.keyCode==53 && !e.modifierFlags.contains(.shift) {s.release();return nil}
            if !s.pad.online {
                if e.type == .keyDown && e.keyCode==36 {s.connect();return nil}
                return e
            }
            if e.type == .keyDown && e.modifierFlags.contains(.command) && [12,13,48,4,46].contains(e.keyCode) {
                s.release();return e
            }
            s.event(e);return nil
        }

    }
    func connect(){
        guard task==nil, win.isKeyWindow else {return}
        let ports=((try? FileManager.default.contentsOfDirectory(atPath:"/dev")) ?? []).filter{$0.hasPrefix("cu.usbmodem")}.sorted()
        let alert=NSAlert()
        guard !ports.isEmpty else {
            alert.messageText="Connect the Xperia by USB first"
            alert.runModal()
            return
        }
        let menu=NSPopUpButton(frame:NSRect(x:0,y:0,width:270,height:28))
        menu.addItems(withTitles:ports)
        alert.messageText="Select the Xperia USB port"
        alert.informativeText="Use only a trusted cable. After clicking Listen, launch Togari Remote from the phone’s Applications menu."
        alert.accessoryView=menu
        alert.addButton(withTitle:"Listen")
        alert.addButton(withTitle:"Cancel")
        guard alert.runModal() == .alertFirstButtonReturn, let port=menu.titleOfSelectedItem else {return}
        let p=Process(), input=Pipe(), output=Pipe()
        p.executableURL=URL(fileURLWithPath:"/usr/bin/python3")
        p.arguments=["-IBu",Bundle.main.url(forResource:"bridge",withExtension:"py")!.path,"/dev/"+port]
        p.standardInput=input;p.standardOutput=output;p.standardError=FileHandle.nullDevice
        task=p;writer=input.fileHandleForWriting
        pad.busy=true;report="";show("Open Togari Remote on the Xperia now")
        p.terminationHandler={ [weak self] proc in
            DispatchQueue.main.async {
                guard let s=self,s.task === proc else {return}
                s.task=nil;s.writer=nil;s.unlock()
                s.show(s.report.isEmpty ? "Check USB and close other serial sessions" : s.report)
            }
        }
        do {try p.run()} catch {task=nil;writer=nil;pad.busy=false;show("Could not start the USB helper");return}
        DispatchQueue.global().async {
            let file=output.fileHandleForReading
            var line=Data()
            while true {
                let data=file.readData(ofLength:1)
                if data.isEmpty {break}
                if data.first != 10 {line.append(data);continue}
                let msg=String(decoding:line,as:UTF8.self);line.removeAll()
                DispatchQueue.main.async {
                    guard self.task === p, self.writer != nil else {return}
                    if msg.contains("READY") {
                        guard self.win.isKeyWindow,NSApp.isActive else {self.release();return}
                        self.pad.busy=false; self.pad.online=true
                        self.locked=CGAssociateMouseAndMouseCursorPosition(0) == .success
                        if self.locked {NSCursor.hide()}
                        self.show("Press Esc to return to the Mac")

                    } else if msg.contains("ACCESS") {self.report="Check serial port permissions"}
                    else if msg.hasPrefix("CODE ") {
                        self.show("Check code " + String(msg.dropFirst(5).prefix(6)) + " and tap Allow once on Xperia")
                    }
                }
            }
        }
    }
    func unlock(){
        if locked {CGAssociateMouseAndMouseCursorPosition(1);NSCursor.unhide();locked=false}
        pad.online=false;pad.busy=false;held.removeAll();dx=0;dy=0;sx=0;sy=0
    }
    func release(){
        guard writer != nil else {unlock();return}
        if pad.online {send("#R 0 0\n")} else if task?.isRunning==true {task?.terminate()}
        unlock();report="Click the pad to reconnect";show(report)
        try? writer?.close();writer=nil
    }
    func send(_ s:String){
        do {try writer?.write(contentsOf:Data(s.utf8))}
        catch {unlock();try? writer?.close();writer=nil;show("USB disconnected")}
    }
    func key(_ k:Int,_ on:Bool) {
        if held.contains(k)==on {return}
        if on {held.insert(k)} else {held.remove(k)}
        send("#K \(k) \(on ? 1 : 0)\n")
    }
    func event(_ e:NSEvent){
        let f=e.modifierFlags
        if e.type == .keyDown || e.type == .keyUp || e.type == .flagsChanged {
            key(0xffe1,f.contains(.shift) && e.keyCode != 53)
            key(0xffe3,f.contains(.control) || f.contains(.command))
            key(0xffe9,f.contains(.option))
            if e.type != .flagsChanged,let k=codeMap[e.keyCode] {key(k,e.type == .keyDown)}
            return
        }
        switch e.type {
        case .mouseMoved,.leftMouseDragged,.rightMouseDragged,.otherMouseDragged:
            dx+=Double(e.deltaX)*1.55;dy+=Double(e.deltaY)*1.55
            let x=max(-2048,min(2048,Int(dx))),y=max(-2048,min(2048,Int(dy)))
            if x != 0 || y != 0 {send("#M \(x) \(y)\n");dx-=Double(x);dy-=Double(y)}
        case .leftMouseDown,.leftMouseUp,.rightMouseDown,.rightMouseUp,.otherMouseDown,.otherMouseUp:
            let b=e.buttonNumber==0 ? 1 : e.buttonNumber==1 ? 3 : 2
            let down=[NSEvent.EventType.leftMouseDown,.rightMouseDown,.otherMouseDown].contains(e.type)
            send("#B \(b) \(down ? 1 : 0)\n")
        case .scrollWheel:
            let scale=e.hasPreciseScrollingDeltas ? 0.032 : 1.0
            sx+=Double(e.scrollingDeltaX)*scale;sy+=Double(e.scrollingDeltaY)*scale
            for a in [0,1] {
                let v = a==0 ? sy : sx
                let b = (a==0 ? 4 : 6)+(v<0 ? 1 : 0)
                if abs(v)>=1 {send(String(repeating:"#B \(b) 1\n#B \(b) 0\n",count:min(8,abs(Int(v)))))}
            }
            sx.formTruncatingRemainder(dividingBy:1);sy.formTruncatingRemainder(dividingBy:1)
        default:break
        }
    }
    func windowDidResignKey(_ n:Notification){release()}
    func applicationWillResignActive(_ n:Notification){release()}
    func applicationWillTerminate(_ n:Notification){release()}
    func applicationShouldTerminateAfterLastWindowClosed(_ a:NSApplication)->Bool {true}
}
let app=NSApplication.shared
let driver=Control()
app.setActivationPolicy(.regular)
let menu=NSMenu(), item=NSMenuItem()
let actions=NSMenu()
actions.addItem(withTitle:"Quit Togari Remote",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
item.submenu=actions;menu.addItem(item);app.mainMenu=menu
app.delegate=driver;app.run()
