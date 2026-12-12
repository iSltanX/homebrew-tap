cask "nasq" do
  version "27.0.0"
  sha256 "cc245e2a310570f7be0d745c9996ea172ec92117af470090e2efb5ff1ba36456"

  url "https://github.com/iSltanX/Nasq/releases/download/v#{version}/Nasaq_#{version}_aarch64.dmg"
  name "Nasq"
  desc "Format and shorten Arabic text for publication"
  homepage "https://github.com/iSltanX/Nasq"

  auto_updates true
  depends_on arch: :arm64
  depends_on :macos

  app "Nasaq.app"
end
