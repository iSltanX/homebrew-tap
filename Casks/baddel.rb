cask "baddel" do
  version "2.1.0"
  sha256 "fd641eec8722b1afeb363bb8f18b2f9db7b137834d0002f84461c1b9cd04a9d8"

  url "https://github.com/iSltanX/Baddel/releases/download/v#{version}/Baddel_#{version}_universal.dmg"
  name "Baddel"
  desc "Correct text typed with the wrong Arabic or English keyboard layout"
  homepage "https://github.com/iSltanX/Baddel"

  auto_updates true
  depends_on macos: :ventura

  app "Baddel.app"
end
