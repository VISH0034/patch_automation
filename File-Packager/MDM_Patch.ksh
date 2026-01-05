#!/bin/ksh
# --------------------------------------------------------------
# File: MDM_Patch.ksh
# Desc: Deploy UNIX files from this patch to the necessary directories while making
#       backup copies of the files first.
# 02-NOV-11 DME  Added sections for l10nFiles, deprecatedL10nFiles, newMDMHomeDirs
# 08-DEC-11 DME  Added sections for lploaderFiles, deprecatedLploaderFiles
# --------------------------------------------------------------

pgm=`basename $0`
print '*******************************************************'
print Starting $pgm ...

backupSuffix=pre_patch_01052021

homeDir=${MDM_HOME}
interfaceDir=${WACS_INTERFACES}

binFiles=
deprecatedBinFiles=
ctlFiles=
deprecatedCtlFiles=
l10nFiles=
deprecatedL10nFiles=
lploaderFiles=
deprecatedLploaderFiles=
dbaFiles=
deprecatedDbaFiles=
newInterfaceDirs=
newMDMHomeDirs=

function abortnow {
  echo Aborting now for the following reason:
  echo $*
  exit 1
}

function bkupDeprecatedBinFiles {
  deprecatedBinFiles=$*
  if [ -f ${homeDir}/bin/${deprecatedBinFiles} ]; then
    print '* ' ${homeDir}/bin/${deprecatedBinFiles} ' is to be deprecated.'
    cp ${homeDir}/bin/${deprecatedBinFiles} ${homeDir}/bin/${deprecatedBinFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedBinFiles}
    print '* ' Backed up deprecated file to ${homeDir}/bin/${deprecatedBinFiles}_${backupSuffix}.
    rm ${homeDir}/bin/${deprecatedBinFiles}
    print '* ' Removed deprecated file ${homeDir}/bin/${deprecatedBinFiles}.
  fi
}

function bkupDeprecatedCtlFiles {
  deprecatedCtlFiles=$*
  if [ -f ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ]; then
    print '* ' ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ' is to be deprecated.'
    cp ${homeDir}/ldr/ctl/${deprecatedCtlFiles} ${homeDir}/ldr/ctl/${deprecatedCtlFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedCtlFiles}
    print '* ' Backed up deprecated file to ${homeDir}/ldr/ctl/${deprecatedCtlFiles}_${backupSuffix}.
    rm ${homeDir}/ldr/ctl/${deprecatedCtlFiles}
    print '* ' Removed deprecated file ${homeDir}/ldr/ctl/${deprecatedCtlFiles}.
  fi
}

function bkupDeprecatedL10nFiles {
  deprecatedL10nFiles=$*
  if [ -f ${homeDir}/l10n/common/${deprecatedL10nFiles} ]; then
    print '* ' ${homeDir}/l10n/common/${deprecatedL10nFiles} ' is to be deprecated.'
    cp ${homeDir}/l10n/common/${deprecatedL10nFiles} ${homeDir}/l10n/common/${deprecatedL10nFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedL10nFiles}
    print '* ' Backed up deprecated file to ${homeDir}/l10n/common/${deprecatedL10nFiles}_${backupSuffix}.
    rm ${homeDir}/l10n/common/${deprecatedL10nFiles}
    print '* ' Removed deprecated file ${homeDir}/l10n/common/${deprecatedL10nFiles}.
  fi
}

function bkupDeprecatedLploaderFiles {
  deprecatedLploaderFiles=$*
  if [ -f ${homeDir}/LPLoader/${deprecatedLploaderFiles} ]; then
    print '* ' ${homeDir}/LPLoader/${deprecatedLploaderFiles} ' is to be deprecated.'
    cp ${homeDir}/LPLoader/${deprecatedLploaderFiles} ${homeDir}/LPLoader/${deprecatedLploaderFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedLploaderFiles}
    print '* ' Backed up deprecated file to ${homeDir}/LPLoader/${deprecatedLploaderFiles}_${backupSuffix}.
    rm ${homeDir}/LPLoader/${deprecatedLploaderFiles}
    print '* ' Removed deprecated file ${homeDir}/LPLoader/${deprecatedLploaderFiles}.
  fi
}

function bkupDeprecatedDbaFiles {
  deprecatedDbaFiles=$*
  if [ -f ${homeDir}/dba/${deprecatedDbaFiles} ]; then
    print '* ' ${homeDir}/dba/${deprecatedDbaFiles} ' is to be deprecated.'
    cp ${homeDir}/dba/${deprecatedDbaFiles} ${homeDir}/dba/${deprecatedDbaFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${deprecatedDbaFiles}
    print '* ' Backed up deprecated file to ${homeDir}/dba/${deprecatedDbaFiles}_${backupSuffix}.
    rm ${homeDir}/dba/${deprecatedDbaFiles}
    print '* ' Removed deprecated file ${homeDir}/dba/${deprecatedDbaFiles}.
  fi
}

function deployBinFiles {
  binFiles=$*
  print '* ' ${homeDir}/bin/${binFiles} ' is to be deployed.'
  if [ -f ${homeDir}/bin/${binFiles} ]; then
    cp ${homeDir}/bin/${binFiles} ${homeDir}/bin/${binFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${binFiles}
    print '* ' Backed up file to ${homeDir}/bin/${binFiles}_${backupSuffix}.
  fi
  cp source/bin/${binFiles} ${homeDir}/bin
  [ $? -ne 0 ] && abortnow Error copying file ${binFiles}
  print '* ' Deployed source/bin/${binFiles} to ${homeDir}/bin.
}

function deployCtlFiles {
  ctlFiles=$*
  print '* ' ${homeDir}/ldr/ctl/${ctlFiles} ' is to be deployed.'
  if [ -f ${homeDir}/ldr/ctl/${ctlFiles} ]; then
    cp ${homeDir}/ldr/ctl/${ctlFiles} ${homeDir}/ldr/ctl/${ctlFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${ctlFiles}
    print '* ' Backed up file to ${homeDir}/ldr/ctl/${ctlFiles}_${backupSuffix}.
  fi
  cp source/ldr/ctl/${ctlFiles} ${homeDir}/ldr/ctl
  [ $? -ne 0 ] && abortnow Error copying file ${ctlFiles}
  print '* ' Deployed source/ldr/ctl/${ctlFiles} to ${homeDir}/ldr/ctl.
}

function deployL10nFiles {
  l10nFiles=$*
  print '* ' ${homeDir}/l10n/common/${l10nFiles} ' is to be deployed.'
  if [ -f ${homeDir}/l10n/common/${l10nFiles} ]; then
    cp ${homeDir}/l10n/common/${l10nFiles} ${homeDir}/l10n/common/${l10nFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${l10nFiles}
    print '* ' Backed up file to ${homeDir}/l10n/common/${l10nFiles}_${backupSuffix}.
  fi
  cp source/l10n/common/${l10nFiles} ${homeDir}/l10n/common
  [ $? -ne 0 ] && abortnow Error copying file ${l10nFiles}
  print '* ' Deployed source/l10n/common/${l10nFiles} to ${homeDir}/l10n/common.
}

function deployLploaderFiles {
  lploaderFiles=$*
  print '* ' ${homeDir}/LPLoader/${lploaderFiles} ' is to be deployed.'
  if [ -f ${homeDir}/LPLoader/${lploaderFiles} ]; then
    cp ${homeDir}/LPLoader/${lploaderFiles} ${homeDir}/LPLoader/${lploaderFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${lploaderFiles}
    print '* ' Backed up Static LPLoader file to ${homeDir}/LPLoader/${lploaderFiles}_${backupSuffix}.
  fi
  cp source/LPLoader/${lploaderFiles} ${homeDir}/LPLoader
  [ $? -ne 0 ] && abortnow Error copying file ${lploaderFiles}
  print '* ' Deployed Static LPLoader source/LPLoader/${lploaderFiles} to ${homeDir}/LPLoader.
}

function deployDbaFiles {
  dbaFiles=$*
  print '* ' ${homeDir}/dba/${dbaFiles} ' is to be deployed.'
  if [ -f ${homeDir}/dba/${dbaFiles} ]; then
    cp ${homeDir}/dba/${dbaFiles} ${homeDir}/dba/${dbaFiles}_${backupSuffix}
    [ $? -ne 0 ] && abortnow Error backing up file ${dbaFiles}
    print '* ' Backed up file to ${homeDir}/dba/${dbaFiles}_${backupSuffix}.
  fi
  cp source/dba/${dbaFiles} ${homeDir}/dba
  [ $? -ne 0 ] && abortnow Error copying file ${dbaFiles}
  print '* ' Deployed source/dba/${dbaFiles} to ${homeDir}/dba.
}

print '* Checking Variables Used in Deployment'
[ -z "${homeDir}" ] && abortnow Error - the UNIX variable $${MDM_HOME} is not set.
[ ! -d ${homeDir}/bin ] && abortnow Error - the directory ${MDM_HOME}/bin does not exist.
[ ! -d ${homeDir}/ldr/ctl ] && abortnow Error - the directory ${MDM_HOME}/ldr/ctl does not exist.
[ ! -d ${homeDir}/dba ] && abortnow Error - the directory ${MDM_HOME}/dba does not exist.

print '* '
print '* Creating $MDM_HOME Directories'
for bDir in `echo ${newMDMHomeDirs}`
do
  mkdir -p ${homeDir}/${bDir}
  print '* ' ${homeDir}/${bDir}
  [ $? -ne 0 ] && abortnow Error Creating Directory ${homeDir}/${bDir}
done

print '* '
print '* Deploying Unix Files'

print '* Deprecate Bin Files'
for aFile in `echo ${deprecatedBinFiles}`
do
  bkupDeprecatedBinFiles ${aFile}
done

print '* '
print '* Deprecate Ctl Files'
for aFile in `echo ${deprecatedCtlFiles}`
do
  bkupDeprecatedCtlFiles ${aFile}
done

print '* '
print '* Deprecate l10n Files'
for aFile in `echo ${deprecatedL10nFiles}`
do
  bkupDeprecatedL10nFiles ${aFile}
done

print '* '
print '* Deprecate Static LPLoader Files'
for aFile in `echo ${deprecatedLploaderFiles}`
do
  bkupDeprecatedLploaderFiles ${aFile}
done

print '* '
print '* Deprecate Dba Files'
for aFile in `echo ${deprecatedDbaFiles}`
do
  bkupDeprecatedDbaFiles ${aFile}
done

print '* '
print '* Deploy Bin Files'
for aFile in `echo ${binFiles}`
do
  deployBinFiles ${aFile}
done

print '* '
print '* Deploy Ctl Files'
for aFile in `echo ${ctlFiles}`
do
  deployCtlFiles ${aFile}
done

print '* '
print '* Deploy l10n Files'
for aFile in `echo ${l10nFiles}`
do
  deployL10nFiles ${aFile}
done

print '* '
print '* Deploy Static LPLoader Files'
for aFile in `echo ${lploaderFiles}`
do
  deployLploaderFiles ${aFile}
done

print '* '
print '* Deploy Dba Files'
for aFile in `echo ${dbaFiles}`
do
  deployDbaFiles ${aFile}
done

print '* '
print '* Chmod ksh files'
chmod 744 ${MDM_HOME}/bin/*.ksh
dos2unix ${MDM_HOME}/bin/*.ksh

print '* '
print '* Creating Interface Directories'
for aDir in `echo ${newInterfaceDirs}`
do
  mkdir -p ${interfaceDir}/${aDir}/outgoing/history
  print '* ' ${interfaceDir}/${aDir}/outgoing/history created.
  [ $? -ne 0 ] && abortnow Error Creating Directory ${interfaceDir}/${aDir}/outgoing/history
  mkdir -p ${interfaceDir}/${aDir}/incoming/history
  print '* ' ${interfaceDir}/${aDir}/incoming/history created.
  [ $? -ne 0 ] && abortnow Error Creating Directory ${interfaceDir}/${aDir}/incoming/history
  print '* Manually establish the proper security permissions for the new directories created above '
  print '* to conform to your security policies.'
done

print '* '
print Finished $pgm.
print '*******************************************************'
exit 0

