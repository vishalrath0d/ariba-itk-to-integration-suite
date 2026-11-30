# owner: Procurement IT | volume: 200 rows/day | business impact: high
export site=nimbus-T
export product=Buyer
export event="Import Batch Data"
export fullload=false
export topDir="${ITK_HOME:-$PWD/legacy-itk}/data/incremental-masterdata"
export returnExitStatus=1
