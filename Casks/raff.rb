cask "raff" do
  version "9.0.0"
  sha256 "f8b366b3ef369a8c2650beedddfb5dbb6b2c26d0526bfa1ccd640314eee8e1e2"

  url "https://github.com/iSltanX/Raff/releases/download/v#{version}/Raff_#{version}_aarch64.dmg"
  name "Raff"
  desc "Clipboard manager with searchable local history"
  homepage "https://github.com/iSltanX/Raff"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :monterey

  app "Raff.app"
end
