param([string]$Config = "configs/default.yaml", [int]$Limit = 0)
$args = @("fetch", "-c", $Config)
if ($Limit -gt 0) { $args += @("--limit", "$Limit") }
python -m svavani.cli @args
