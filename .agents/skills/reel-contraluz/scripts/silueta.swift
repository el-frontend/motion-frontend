// macOS. Lee fotogramas BGRA de FFmpeg y escribe máscaras grises de 8 bits,
// una por fotograma, con el mismo tamaño y orden. Blanco = persona.
import Foundation
import Vision
import CoreImage

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

let args = CommandLine.arguments
guard args.count == 3, let w = Int(args[1]), let h = Int(args[2]),
      (16...8192).contains(w), (16...8192).contains(h) else {
    fail("Uso: silueta ANCHO ALTO < entrada.bgra > salida.gray")
}

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8
let handler = VNSequenceRequestHandler()
let context = CIContext(options: [.cacheIntermediates: false, .workingColorSpace: NSNull()])
var tmp: CVPixelBuffer?
guard CVPixelBufferCreate(nil, w, h, kCVPixelFormatType_32BGRA,
                          [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &tmp) == kCVReturnSuccess,
      let pixel = tmp else { fail("No se pudo reservar el fotograma") }
var mask = [UInt8](repeating: 0, count: w * h)
var count = 0
while true {
    let used: Bool = autoreleasepool {
        CVPixelBufferLockBaseAddress(pixel, [])
        let address = CVPixelBufferGetBaseAddress(pixel)!
        let stride = CVPixelBufferGetBytesPerRow(pixel)
        for y in 0..<h {
            let n = fread(address.advanced(by: y * stride), 1, w * 4, stdin)
            if n != w * 4 {
                CVPixelBufferUnlockBaseAddress(pixel, [])
                if n == 0 && y == 0 && feof(stdin) != 0 { return false }
                fail("Fotograma incompleto en \(count)")
            }
        }
        CVPixelBufferUnlockBaseAddress(pixel, [])
        do { try handler.perform([request], on: pixel) }
        catch { fail("Vision, fotograma \(count): \(error)") }
        guard let result = request.results?.first else { fail("Sin máscara en \(count)") }
        let img = CIImage(cvPixelBuffer: result.pixelBuffer, options: [.colorSpace: NSNull()])
        let sx = CGFloat(w) / img.extent.width, sy = CGFloat(h) / img.extent.height
        let scaled = img.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
        context.render(scaled, toBitmap: &mask, rowBytes: w, bounds: CGRect(x: 0,y: 0,width: w,height: h),
                       format: .L8, colorSpace: nil)
        guard fwrite(mask, 1, w*h, stdout) == w*h else { fail("Error al escribir la máscara") }
        return true
    }
    if !used { break }
    count += 1
}
if count == 0 { fail("No se recibieron fotogramas") }
FileHandle.standardError.write(Data("Máscaras generadas: \(count)\n".utf8))
