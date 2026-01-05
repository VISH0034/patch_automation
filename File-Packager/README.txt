--------------------------------------------------------------------------------------------------------------
-- Copyright (C) 2024 Landis+Gyr. All rights reserved.
--------------------------------------------------------------------------------------------------------------

Patch Installation Instructions:
--------------------------------
 * Copy this hot patch to the database server directory $MDM_HOME/patch, unzip the file,
   remove the zip file, and then change directories to the hot patch directory.
 * Verify $MDM_HOME/patch/definitions.sql are accurate for the target MDMS environment the patch is
   being applied to.
 * Log into SQLPlus using the following command: sqlplus /@$MDMS_OWNER
 * Apply the Hot Patch by running build.sql.
 * Check build.log_<DD-MON-YY_HHMMSS> for any ORA- and SP2- errors.
 * After the script has been applied in the MDMS schema, check the spool file for errors.

Troubleshooting Help:
---------------------
When running build.sql, if an 'ORA-20001: ERROR: Partition values in definitions.sql do not match schema build'
is returned, update $MDM_HOME/patch/definitions.sql so that the variable mentioned in the error matches the number
of physical partitions on the table mentioned in the error.
