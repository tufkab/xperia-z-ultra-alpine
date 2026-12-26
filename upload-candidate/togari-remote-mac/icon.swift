import AppKit
let out = URL(fileURLWithPath:"Remote.iconset",isDirectory:true)
try FileManager.default.createDirectory(at:out,withIntermediateDirectories:true)
for size in [16,32,128,256,512] {
 for scale in [1,2] {
 let n=size*scale
 let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:n,pixelsHigh:n,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
 let ctx=NSGraphicsContext(bitmapImageRep:bmp)!
 NSGraphicsContext.current=ctx
 ctx.cgContext.scaleBy(x:CGFloat(n)/1024,y:CGFloat(n)/1024)
 func col(_ hex:Int)->NSColor { NSColor(srgbRed:CGFloat(hex>>16)/255,green:CGFloat((hex>>8)&255)/255,blue:CGFloat(hex&255)/255,alpha:1) }
 func rect(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ r:CGFloat)->NSBezierPath {NSBezierPath(roundedRect:NSRect(x:x,y:y,width:w,height:h),xRadius:r,yRadius:r)}
 let bg=rect(84,84,856,856,200)
 NSGradient(starting:col(0x102435),ending:col(0x245769))!.draw(in:bg,angle:90)
 col(0x438697).setStroke();bg.lineWidth=5;bg.stroke()
 let screen=rect(217,295,586,438,65)
 col(0xa6fff0).setStroke();screen.lineWidth=30;screen.stroke()
 col(0x80e6d9).setFill()
 for i in 0..<5 { for j in 0..<2 {rect(280+i*96,601-j*86,70,57,14).fill()} }
 rect(340,426,320,51,13).fill()
 let pointer=NSBezierPath()
 pointer.move(to:NSPoint(x:541,y:513))
 for (x,y) in [(573,164),(659,248),(727,130),(805,175),(733,292),(849,315)] {pointer.line(to:NSPoint(x:x,y:y))}
 pointer.close();pointer.lineJoinStyle = .round
 col(0x153546).setStroke();pointer.lineWidth=51;pointer.stroke()
 col(0xffffff).setFill();pointer.fill()
 ctx.flushGraphics();NSGraphicsContext.current=nil
 let name="icon_\(size)x\(size)"+(scale==2 ? "@2x":"")+".png"
 try bmp.representation(using:.png,properties:[:])!.write(to:out.appendingPathComponent(name))
 }
}
