// apple_vision_segment.swift — Native macOS Apple Vision Person Segmentation (.accurate)
// Build: swiftc -O scripts/apple_vision_segment.swift -o /tmp/person_seg
// Run:   /tmp/person_seg <input_frames_dir> <output_masks_dir>
// Encode lossless matte:
//   ffmpeg -y -framerate 30 -i <output_masks_dir>/f_%04d.png -c:v ffv1 -pix_fmt gray hero_matte.mkv

import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("Usage: person_seg <input_dir> <output_dir>\n", stderr)
    exit(1)
}
let inDir = args[1]
let outDir = args[2]
let fm = FileManager.default
try? fm.createDirectory(atPath: outDir, withIntermediateDirectories: true)

let files = try fm.contentsOfDirectory(atPath: inDir)
    .filter { $0.hasSuffix(".png") || $0.hasSuffix(".jpg") || $0.hasSuffix(".jpeg") }
    .sorted()
let ciContext = CIContext(options: nil)

for file in files {
    let inPath = (inDir as NSString).appendingPathComponent(file)
    let outPath = (outDir as NSString).appendingPathComponent((file as NSString).deletingPathExtension + ".png")
    guard let ciImage = CIImage(contentsOf: URL(fileURLWithPath: inPath)) else { continue }
    let request = VNGeneratePersonSegmentationRequest()
    request.qualityLevel = .accurate
    request.outputPixelFormat = kCVPixelFormatType_OneComponent8
    let handler = VNImageRequestHandler(ciImage: ciImage, options: [:])
    try handler.perform([request])
    if let result = request.results?.first {
        let maskCI = CIImage(cvPixelBuffer: result.pixelBuffer)
        let sx = ciImage.extent.width / maskCI.extent.width
        let sy = ciImage.extent.height / maskCI.extent.height
        let scaled = maskCI.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
        if let cgImg = ciContext.createCGImage(scaled, from: ciImage.extent) {
            let rep = NSBitmapImageRep(cgImage: cgImg)
            if let pngData = rep.representation(using: .png, properties: [:]) {
                try pngData.write(to: URL(fileURLWithPath: outPath))
            }
        }
    }
}
print("Segmented \(files.count) frames.")
