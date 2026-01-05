import Foundation

enum NetworkError: Error {
    case serverError(String)
}

struct NetworkManager {
    static let backendURL = URL(string: "http://10.0.2.2:5000/upload")! // change to backend address

    static func uploadVideo(fileUrl: URL) async throws -> String {
        var req = URLRequest(url: backendURL)
        req.httpMethod = "POST"

        let boundary = "Boundary-\(UUID().uuidString)"
        req.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

        var data = Data()
        let filename = fileUrl.lastPathComponent
        let mimetype = "video/mp4"
        let fieldName = "video"

        data.appendString("--\(boundary)\r\n")
        data.appendString("Content-Disposition: form-data; name=\"")
        data.appendString(fieldName)
        data.appendString("\"; filename=\"")
        data.appendString(filename)
        data.appendString("\"\r\n")
        data.appendString("Content-Type: \(mimetype)\r\n\r\n")
        data.append(try Data(contentsOf: fileUrl))
        data.appendString("\r\n")
        data.appendString("--\(boundary)--\r\n")

        let (respData, resp) = try await URLSession.shared.upload(for: req, from: data)

        guard let http = resp as? HTTPURLResponse else {
            throw NetworkError.serverError("Invalid response")
        }

        if http.statusCode >= 400 {
            let s = String(data: respData, encoding: .utf8) ?? ""
            throw NetworkError.serverError(s)
        }

        return String(data: respData, encoding: .utf8) ?? ""
    }
}

fileprivate extension Data {
    mutating func appendString(_ s: String) {
        if let d = s.data(using: .utf8) {
            append(d)
        }
    }
}
