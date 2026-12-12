cask "raff" do
  version "8.0.0"
  sha256 "22cfea3e1efebff2fb5096f7e71b8b573c66f0cc69fde15c0851977b63afbaa4"

  url "https://github.com/iSltanX/Raff/releases/download/v#{version}/Raff_#{version}_aarch64.dmg"
  name "Raff"
  desc "Clipboard manager with searchable local history"
  homepage "https://github.com/iSltanX/Raff"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :monterey

  app "Raff.app"
end
