class Tastir < Formula
  desc "Measure typography and validate layouts against design contracts"
  homepage "https://github.com/iSltanX/tastir"
  url "https://github.com/iSltanX/tastir/releases/download/v0.2.0/tastir-0.2.0-aarch64-apple-darwin.tar.gz"
  sha256 "ccd6a22078c6f082f5af94e12a0fdfcf38274663780f8a1426939f68d9d5eb35"
  license any_of: ["MIT", "Apache-2.0"]

  depends_on arch: :arm64
  depends_on :macos

  def install
    bin.install "tastir"
    doc.install "THIRD-PARTY-NOTICES.md"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/tastir --version")
    system bin/"tastir", "schema", "--out", testpath/"schemas"
    system bin/"tastir", "schema", "--check", testpath/"schemas"
  end
end
