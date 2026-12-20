import Foundation
import Vision
import AppKit

let args = Array(CommandLine.arguments.dropFirst())
for path in args {
    let url = URL(fileURLWithPath: path)
    guard let img = NSImage(contentsOf: url), let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff) else { continue }
    let w = Double(rep.pixelsWide), h = Double(rep.pixelsHigh)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    req.usesLanguageCorrection = false
    let handler = VNImageRequestHandler(url: url, options: [:])
    do { try handler.perform([req]) } catch { fputs("error \(error)\n", stderr); continue }
    var rows: [[String: Any]] = []
    if let results = req.results {
        for obs in results {
            guard let cand = obs.topCandidates(1).first else { continue }
            let b = obs.boundingBox
            rows.append([
                "text": cand.string,
                "x": Int(round(b.minX * w)),
                "y": Int(round((1-b.maxY) * h)),
                "x2": Int(round(b.maxX * w)),
                "y2": Int(round((1-b.minY) * h)),
                "conf": cand.confidence
            ])
        }
    }
    let out: [String: Any] = ["file": url.lastPathComponent, "width": Int(w), "height": Int(h), "lines": rows]
    if let data = try? JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]), let s = String(data:data, encoding:.utf8) {
        print(s)
    }
}
