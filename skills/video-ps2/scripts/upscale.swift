// Memperbesar video 2x (atau 1.5x) dengan upscaler AI bawaan macOS (VideoToolbox, macOS 26+).
// Membaca frame NV12 mentah dari stdin, menulis frame NV12 mentah ke stdout. Dipanggil oleh ps2.py perbesar.
import Foundation
import VideoToolbox
import CoreVideo

func gagal(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
guard CommandLine.arguments.count == 4, let w = Int(CommandLine.arguments[1]), let h = Int(CommandLine.arguments[2]),
      let skala = Float(CommandLine.arguments[3]) else { gagal("pakai: upscale LEBAR TINGGI SKALA") }
guard VTLowLatencySuperResolutionScalerConfiguration.isSupported else { gagal("Upscaler Apple tidak didukung di Mac ini.") }
let bisa = VTLowLatencySuperResolutionScalerConfiguration.supportedScaleFactors(frameWidth: w, frameHeight: h)
guard bisa.contains(skala) else { gagal("Skala \(skala) tidak didukung untuk \(w)x\(h); yang bisa: \(bisa)") }
let cfg = VTLowLatencySuperResolutionScalerConfiguration(frameWidth: w, frameHeight: h, scaleFactor: skala)
let W = Int(Float(w) * skala), H = Int(Float(h) * skala)
let nv12 = kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange
guard cfg.supportedPixelFormats.contains(nv12) else { gagal("Format NV12 tidak didukung: \(cfg.supportedPixelFormats)") }

func buffer(_ w: Int, _ h: Int, _ attr: [String: Any]) -> CVPixelBuffer {
    var a = attr; a[kCVPixelBufferPixelFormatTypeKey as String] = nv12
    var b: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, w, h, nv12, a as CFDictionary, &b) == 0, let b else { gagal("Gagal membuat buffer") }
    return b
}
func tiapBaris(_ b: CVPixelBuffer, _ w: Int, _ h: Int, _ f: (UnsafeMutableRawPointer, Int) -> Void) {
    CVPixelBufferLockBaseAddress(b, []); defer { CVPixelBufferUnlockBaseAddress(b, []) }
    for p in 0..<2 {
        let dasar = CVPixelBufferGetBaseAddressOfPlane(b, p)!, langkah = CVPixelBufferGetBytesPerRowOfPlane(b, p)
        for y in 0..<(p == 0 ? h : h / 2) { f(dasar + y * langkah, w) }
    }
}
setvbuf(stdout, nil, _IOFBF, 1 << 22)
let proses = VTFrameProcessor()
do { try proses.startSession(configuration: cfg) } catch { gagal("Sesi gagal: \(error)") }
nonisolated(unsafe) var n: Int64 = 0
while true {
    let masuk = buffer(w, h, cfg.sourcePixelBufferAttributes)
    var habis = false, sebagian = false, pertama = true
    tiapBaris(masuk, w, h) { p, k in
        if habis { return }
        if fread(p, 1, k, stdin) != k { habis = true; sebagian = !pertama }
        pertama = false
    }
    if habis { if sebagian { gagal("Frame terakhir tidak utuh") }; break }
    let keluar = buffer(W, H, cfg.destinationPixelBufferAttributes)
    let t = CMTime(value: n, timescale: 24)
    guard let a = VTFrameProcessorFrame(buffer: masuk, presentationTimeStamp: t),
          let b = VTFrameProcessorFrame(buffer: keluar, presentationTimeStamp: t) else { gagal("Frame gagal dibuat") }
    let par = VTLowLatencySuperResolutionScalerParameters(sourceFrame: a, destinationFrame: b)
    let selesai = DispatchSemaphore(value: 0)
    proses.process(parameters: par) { _, e in
        if let e { gagal("Frame \(n) gagal: \(e)") }
        selesai.signal()
    }
    selesai.wait()
    tiapBaris(keluar, W, H) { p, k in if fwrite(p, 1, k, stdout) != k { gagal("Gagal menulis") } }
    n += 1
}
fflush(stdout)
proses.endSession()
FileHandle.standardError.write("\(n) frame \(w)x\(h) -> \(W)x\(H)\n".data(using: .utf8)!)
