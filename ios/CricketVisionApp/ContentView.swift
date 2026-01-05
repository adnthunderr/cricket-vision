import SwiftUI

struct ContentView: View {
    @State private var showingPicker = false
    @State private var videoURL: URL? = nil
    @State private var uploadResult: String = ""

    var body: some View {
        VStack(spacing: 20) {
            Text("CricketVision — Video Analyzer")
                .font(.title2)

            if let url = videoURL {
                Text("Selected: \(url.lastPathComponent)")
                    .lineLimit(1)
                Button("Upload") {
                    uploadResult = "Uploading..."
                    Task {
                        do {
                            let res = try await NetworkManager.uploadVideo(fileUrl: url)
                            uploadResult = "Success: \(res)"
                        } catch {
                            uploadResult = "Upload failed: \(error.localizedDescription)"
                        }
                    }
                }
            }

            Button(action: { showingPicker = true }) {
                Text("Pick or Record Video")
            }

            Text(uploadResult)
                .font(.footnote)
                .foregroundColor(.gray)

            Spacer()
        }
        .padding()
        .sheet(isPresented: $showingPicker) {
            VideoPicker(videoURL: $videoURL)
        }
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
}
