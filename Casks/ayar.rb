cask "ayar" do
  version "0.1.1"
  sha256 "15df1d030c8a29aa465c5823a072420762f33190510da4134ea045d6080f2d28"

  url "https://github.com/iSltanX/AYAR/releases/download/v#{version}/AYAR-#{version}-macos-arm64.zip"
  name "AYAR"
  desc "Check code quality and verify fixes against local project standards"
  homepage "https://github.com/iSltanX/AYAR"

  depends_on arch: :arm64
  depends_on macos: :ventura

  app "AYAR.app"
end
