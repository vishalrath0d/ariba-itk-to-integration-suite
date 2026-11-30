# owner: Procurement IT | volume: 5000 rows/week | business impact: critical
export site=nimbus-T
export product=Buyer
export event="Import Batch Data"
export fullload=true
export topDir="${ITK_HOME:-$PWD/legacy-itk}/data/full-masterdata"
export returnExitStatus=1
