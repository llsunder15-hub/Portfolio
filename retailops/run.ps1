param([int]$Port = 8080)
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force build | Out-Null
javac --release 17 -d build (Get-ChildItem src/retailops/*.java).FullName
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
java -Xmx1g -cp build retailops.Server data/online_retail.csv.gz $Port
