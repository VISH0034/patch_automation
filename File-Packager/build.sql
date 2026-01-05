--------------------------------------------------------------------------------------------------------------
-- Copyright (C) 2016 Landis+Gyr. All rights reserved.
--------------------------------------------------------------------------------------------------------------
col today new_value mydate
select to_char(sysdate,'DD-MON-YY_HHMMSS') today from dual;
set escape off

spool build.log_&mydate

@$MDM_HOME/patch/definitions.sql
@./definitions_custom.sql
set echo &&MDM_echo
set verify &&MDM_verify

undefine MDM_schema_upper
undefine ksh_script_name
col MDM_schema_upper noprint new_value MDM_schema_upper
col ksh_script_name noprint new_value ksh_script_name
set termout off
select upper(user) MDM_schema_upper from dual;
set termout on
set serveroutput on
set timing on

whenever oserror exit failure rollback
whenever sqlerror exit failure rollback

exec dbms_output.enable(1000000);

variable wacs_module_mdms varchar2(20);
variable version_mdms varchar2(50);
variable release_type varchar2(30);

-- Configuration of patch variables
exec :wacs_module_mdms := 'SVCS_MDMS_02012026';
exec :version_mdms := '02012026';
exec :release_type := 'SUPP_PATCH';

-- Apply the DB portion of the patch
@./driver.sql
commit;

-- Run UNIX section of Patch
!chmod 744 $PWD/MDM_Patch.ksh
!$PWD/MDM_Patch.ksh > $PWD/MDM_Patch.log 2>>$PWD/MDM_Patch.log

!exit

-- Post-patch section of the patch
execute pkg_wacs_version.recompile_invalid_objects;
commit;
execute pkg_wacs_version.partial_refresh_mat_views;
commit;
exec update_wacs_read_only('WACS_READ_ONLY');
commit;
execute pkg_manage_operator.refresh_operator;
commit;

set echo off

merge into wacs_version_history a
using (select 'SVCS_MDMS_02012026' wacs_module, '02012026' version, sysdate updated_on, 'SUPP_PATCH' release_type, 'Y' is_hot_patch from dual) b
 on (
  a.wacs_module = b.wacs_module
  and a.version = b.version
  and a.release_type = b.release_type
 )
when not matched then
insert (wacs_module, version, updated_on, release_type, is_hot_patch)
values (b.wacs_module, b.version, sysdate, b.release_type, b.is_hot_patch);

commit;

spool off

!cat $PWD/MDM_Patch.log >> $PWD/build.log_&mydate 2>>$PWD/build.log_&mydate
!exit

set timing off
show errors
exit
