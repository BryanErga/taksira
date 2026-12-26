// Membuang latar foto dan menyimpan objek terbesar saja, supaya mobil lain di belakang tidak ikut.
import Vision; import CoreImage; import Foundation
let a = CommandLine.arguments
for i in stride(from: 1, to: a.count - 1, by: 2) {
    let h = VNImageRequestHandler(url: URL(fileURLWithPath: a[i]))
    let r = VNGenerateForegroundInstanceMaskRequest()
    try h.perform([r])
    guard let o = r.results?.first else { print(a[i], "tidak ada objek"); continue }
    // instanceMask: tiap piksel berisi nomor objek, 0 berarti latar
    let m = o.instanceMask
    CVPixelBufferLockBaseAddress(m, .readOnly)
    var luas = [Int](repeating: 0, count: 256)
    let p = CVPixelBufferGetBaseAddress(m)!.assumingMemoryBound(to: UInt8.self)
    for y in 0..<CVPixelBufferGetHeight(m) { for x in 0..<CVPixelBufferGetWidth(m) { luas[Int(p[y * CVPixelBufferGetBytesPerRow(m) + x])] += 1 } }
    CVPixelBufferUnlockBaseAddress(m, .readOnly)
    let utama = o.allInstances.max { luas[$0] < luas[$1] }!
    let b = try o.generateMaskedImage(ofInstances: [utama], from: h, croppedToInstancesExtent: true)
    try CIContext().writePNGRepresentation(of: CIImage(cvPixelBuffer: b), to: URL(fileURLWithPath: a[i + 1]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
    print(a[i].split(separator: "/").last!, "objek:", o.allInstances.map { luas[$0] })
}
