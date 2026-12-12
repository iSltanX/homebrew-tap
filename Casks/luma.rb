cask "luma" do
  version "1.1.0"
  sha256 "2f8974628110b164af788434b6a04d49e539a3061f6ffb6696549df5599322cf"

  url "https://github.com/iSltanX/Luma/releases/download/v#{version}/Luma_#{version}_universal.dmg"
  name "Luma"
  desc "Distraction-free writing environment for Arabic"
  homepage "https://github.com/iSltanX/Luma"

  depends_on macos: :ventura

  app "Luma.app"
end
