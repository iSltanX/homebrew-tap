cask "naffith" do
  version "0.2.0"
  sha256 "b0900d339e2f5088aa1a27ac52930aea7e90e29369f757fa74574bca994854c4"

  url "https://github.com/iSltanX/naffith/releases/download/v#{version}/_#{version}_aarch64.dmg"
  name "Naffith"
  desc "Preview and run common command-line tasks in Arabic"
  homepage "https://github.com/iSltanX/naffith"

  depends_on arch: :arm64
  depends_on macos: :monterey

  app "نَفِّذ.app"
end
