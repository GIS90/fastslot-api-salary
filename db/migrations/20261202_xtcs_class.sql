-- 系统参数新增分类字段，并补齐 xtcs-class 字典（可重复执行）
SET @xtcs_class_column_exists = (
    SELECT COUNT(*) FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'xtb_xtcs'
      AND COLUMN_NAME = 'class'
);
SET @xtcs_class_ddl = IF(
    @xtcs_class_column_exists = 0,
    'ALTER TABLE `xtb_xtcs` ADD COLUMN `class` varchar(35) COMMENT ''参数分类'' AFTER `md5`',
    'SELECT 1'
);
PREPARE xtcs_class_stmt FROM @xtcs_class_ddl;
EXECUTE xtcs_class_stmt;
DEALLOCATE PREPARE xtcs_class_stmt;

INSERT INTO `csb_enum_key` (`key`, `md5`, `value`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', 'e7417255d51734f70887edc40b0109d9', '系统参数分类', False, False, 'admin', 2
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_key` WHERE `key` = 'xtcs-class');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', '399ea2bb5122b3920cbf1bbc781e5b09', 'DEFAULT', '默认', '参数分类：默认分类', False, False, 'admin', 1
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'DEFAULT');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', '80e697a85b56222820b1a0b33901fa84', 'SETTER', '设置', '参数分类：设置模块', False, False, 'admin', 2
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'SETTER');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', '1d1e7052c3707b3ebffe1e957027dcd8', 'SYSTEM', '系统', '参数分类：系统模块', False, False, 'admin', 3
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'SYSTEM');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', 'ae078ea3790a8787cd099d52a7ac3b33', 'TOOL', '工具', '参数分类：工具模块', False, False, 'admin', 4
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'TOOL');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', 'e5e7f7a389a541e7c4238332af056cc0', 'SALARY', '工资', '参数分类：工资模块', False, False, 'admin', 5
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'SALARY');

INSERT INTO `csb_enum_value` (`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`)
SELECT 'xtcs-class', '8e44146b7f2feb562aba1d43bbf209df', 'FINANCE', '财务', '参数分类：财务模块', False, False, 'admin', 6
WHERE NOT EXISTS (SELECT 1 FROM `csb_enum_value` WHERE `name` = 'xtcs-class' AND `key` = 'FINANCE');

-- 分类选项需要全部出现在查询/表单下拉中，锁定值会被 de.option 接口过滤
UPDATE `csb_enum_value`
SET `lock` = False, `status` = False
WHERE `name` = 'xtcs-class'
  AND `key` IN ('DEFAULT', 'SETTER', 'SYSTEM', 'TOOL', 'SALARY', 'FINANCE');

-- 清理早期脚本误写入的拼写错误分类
DELETE FROM `csb_enum_value`
WHERE `name` = 'xtcs-class' AND `key` = 'STRRER';
