-- 创建数据库 用户 授权
CREATE DATABASE `salary` DEFAULT CHARACTER SET utf8 COLLATE utf8_general_ci;
CREATE USER 'salary'@'%' IDENTIFIED BY '28aa838315633f0e44049ce88de36803';
GRANT ALL ON `salary`.* TO 'salary'@'%';
FLUSH PRIVILEGES;


-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-用户表
DROP TABLES IF EXISTS `xtb_user`;
CREATE TABLE `xtb_user` (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `rtx_id` varchar(35) not null unique COMMENT 'RTX-ID唯一标识，英文+数字组成',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `name` varchar(30) not null COMMENT '名称',
    `password` varchar(120) not null COMMENT '密码[md5加密]',
    `salt` varchar(32) COMMENT '密码盐值，随机MD5-ID[32位]',
    `sex` varchar(2) COMMENT '性别',
    `email` varchar(80) COMMENT '邮箱',
    `phone` varchar(15) COMMENT '电话',
    `avatar` varchar(120) COMMENT '头像地址',
    `introduction` varchar(255) COMMENT '描述',
    `role` text COMMENT '角色RTX-ID值（大写），关联role表，多角色用;分割',
    `department` varchar(64) COMMENT '部门MD5-ID值，关联department表',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1注销；0启用（默认）',

    PRIMARY KEY (`id`)
) COMMENT='系统表-用户表';

-- create index
CREATE UNIQUE INDEX xtb_user_rtx_id_index ON xtb_user (`rtx_id`);

-- insert default admin
insert into
xtb_user(rtx_id, md5, name, `password`, email , phone, avatar, introduction, role, department, create_rtx, status)
VALUES
('admin', '21232f297a57a5a743894a0e4a801fc3', '系统管理员', 'e10adc3949ba59abbe56e057f20f883e', 'gaoming971366@163.com', '13051355646',
'http://2lstore.pygo.space/templates/default.png', 'ADMIN系统管理员', 'ADMIN', '63a9f0ea7bb98050796b649e85481845','admin', FALSE);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-请求表
-- create && index
DROP TABLES IF EXISTS `xtb_request`;
CREATE TABLE `xtb_request`  (
    `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `md5` varchar(64) NOT NULL unique COMMENT '数据唯一标识：MD5-ID',
    `ip` varchar(15) COMMENT '用户请求IP',
    `method` varchar(10) COMMENT '请求方法',
    `params` varchar(100) COMMENT '请求参数',
    `path` varchar(55) COMMENT '请求路径',
    `full_path` varchar(155) COMMENT '请求路径+参数',
    `host_url` varchar(100) COMMENT '请求HOST',
    `url` varchar(255) COMMENT '请求全路径',
    `cost` decimal(10, 4) COMMENT '运行时间',
    `create_rtx` varchar(35) COMMENT '请求访问用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `create_date` date not null COMMENT '创建日期',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `index_id`(`id`) USING HASH COMMENT 'id索引'
) COMMENT='系统表-请求表';
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-角色权限表
-- create table && index
DROP TABLES IF EXISTS `xtb_role`;
CREATE TABLE `xtb_role`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `engname` varchar(35) UNIQUE NOT NULL COMMENT '角色唯一标识，英文+数字组成',
    `chnname` varchar(35) NOT NULL COMMENT '角色中文名称',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `authority` varchar(255) COMMENT '角色权限ID集合，用英文,分割',
    `introduction` text COMMENT '描述',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_role_md5_index`(`md5`) USING HASH COMMENT 'md5唯一索引',
    UNIQUE INDEX `xtb_role_engname_index`(`engname`) USING HASH COMMENT 'engname唯一索引'
) COMMENT='系统表-角色权限表';

-- insert default role
insert into
xtb_role(engname, chnname, md5,  authority, introduction, create_rtx, status, order_id)
VALUES
('ADMIN', '系统管理员角色', '21232f297a57a5a743894a0e4a801fc3', '', '系统所有功能权限（默认）', 'admin', FALSE, 0);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-菜单
-- create table && index
DROP TABLES IF EXISTS `xtb_menu`;
CREATE TABLE `xtb_menu`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(55) NOT NULL COMMENT '路由英文名称，大驼峰命名方式[注：需要与父节点连接映射]，例如SystemMenu',
    `path` varchar(255) NOT NULL COMMENT '路由path，全小写字母[注：需要与父节点连接映射]',
    `title` varchar(35) NOT NULL COMMENT '菜单标题',
    `pid` int NOT NULL COMMENT '父ID',
    `level` int default 1 NOT NULL COMMENT '菜单级别，默认1级菜单，根节点为0',
    `md5` varchar(64) NOT NULL unique COMMENT '数据唯一标识：MD5-ID',
    `type` varchar(35) default 'MENU' NOT NULL COMMENT '菜单类型：MENU=菜单，LINK=外链，BUTTON=按钮',
    `component` varchar(255) NOT NULL COMMENT '路由组件，与Vue router mappings映射[注：需要与父节点连接映射]',
    `hidden` bool default False COMMENT '是否在SideBar显示，默认为false',
    `redirect` varchar(255) COMMENT '菜单重定向，主要用于URL一级菜单跳转',
    `icon` varchar(35) COMMENT '菜单图标',
    `cache` bool default true COMMENT '页面是否进行cache，默认true缓存',
    `affix` bool default false COMMENT '是否在tags-view固定，默认false',
    `full` bool default false COMMENT '是否全屏，默认false',
    `breadcrumb` bool default true COMMENT '是否Breadcrumb中显示，默认true',
    `shortcut` bool default True COMMENT 'Dashboard快捷入口是否显示，默认true',
    `tag` varchar(10) COMMENT '菜单TAG，用于二级菜单',
    `order_id` int default 1 COMMENT '排序编码',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_menu_md5_index`(`md5`) USING HASH COMMENT 'md5唯一索引',
    UNIQUE INDEX `xtb_menu_name_index`(`name`) USING HASH COMMENT 'name唯一索引'
) COMMENT='系统表-菜单';

-- insert default menu
delete from xtb_menu;

insert into
    xtb_menu(id, `title`, `name`, `path`, `pid`, `level`, `md5`, `component`, `hidden`, `redirect`, `icon`, `cache`, `affix`, `full`, `type`, `breadcrumb`, `order_id`, `create_rtx`, `status`, `shortcut`, `tag`)
VALUES
-- root[根节点]
(1, '根节点', 'Root', '/', 0, 0, 'fa03eb688ad8aa1db593d33dabd89bad', '', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 0, 'admin', FALSE, FALSE, ''),


-- 首页[一级菜单]
(2, '首页', 'Home', '/', 1, 1, '8cf04a9734132302f96da8e113e80ce5', '/home', FALSE, '', 'Platform', TRUE, FALSE, FALSE, 'MENU', TRUE, 1, 'admin', FALSE, FALSE, ''),
--   > 控制台[二级菜单]
(3, '控制台', 'HomeDashboard', '/dashboard', 2, 2, '7e359079d011694cfb41d864ea66a5da', '/home/index', FALSE, '', 'Grid', TRUE, TRUE, FALSE, 'MENU', TRUE, 2, 'admin', FALSE, FALSE, ''),
(4, '数据面板', 'HomeDataPan', '/datapan', 2, 2, 'd97c7ab6c1fb8827f81a21c2b8dff8c4', '/home/dataPan', FALSE, '', 'Histogram', TRUE, FALSE, FALSE, 'MENU', TRUE, 3, 'admin', FALSE, FALSE, ''),


-- 工资模块[一级菜单]
(5, '工资', 'Salary', '/salary', 1, 1, 'b083a446a3588547410dbd6c571c2a09', '/salary', FALSE, '', 'Promotion', TRUE, FALSE, FALSE, 'MENU', TRUE, 1000, 'admin', FALSE, FALSE, ''),
--   > 通知管理[二级菜单]
(6, '薪资发放', 'SalaryNotify', '/salary/notify', 5, 2, '365fc754afb9cf062b6563eae3894f55', '/salary/notify', FALSE, '', 'BellFilled', TRUE, FALSE, FALSE, 'MENU', TRUE, 1100, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(7, '钉钉通知', 'SalaryNotifyDtalk', '/salary/notify/dtalk', 6, 3, '735d60bec2c85e6b9b82b40e0bbbcc3f', '/salary/notify/dtalk/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 1101, 'admin', FALSE, TRUE, ''),
(8, '企微通知', 'SalaryNotifyQywx', '/salary/notify/qywx', 6, 3, '288da65f09e781e8406aa6e20ad73843', '/salary/notify/qywx/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 1102, 'admin', FALSE, TRUE, ''),
(9, '邮件通知', 'SalaryNotifyEmail', '/salary/notify/email', 6, 3, '55c26864748b7cd5e79c3cf71ff54c48', '/salary/notify/email/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 1103, 'admin', FALSE, TRUE, ''),
(10, '短信通知', 'SalaryNotifyMessage', '/salary/notify/message', 6, 3, '86a3276bf7aebc620b86e3595998d753', '/salary/notify/message/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 1104, 'admin', FALSE, TRUE, ''),


-- 工具模块[一级菜单]
(11, '工具', 'Tool', '/tool', 1, 1, 'd421fd439cd14456726791338b3b397e', '/tool', FALSE, '', 'Briefcase', TRUE, FALSE, FALSE, 'MENU', TRUE, 2000, 'admin', FALSE, FALSE, ''),
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
--   > 表格工具[二级菜单]
(12, '文档工具', 'ToolOffice', '/tool/office', 11, 2, '5e2046640dc73d9da730f00d30ad8da4', '/tool/office', FALSE, '', 'List', TRUE, FALSE, FALSE, 'MENU', TRUE, 2100, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(13, 'PDF转WORD', 'ToolOfficePdfToWord', '/tool/office/pdf2word', 12, 3, 'a882a196eb0c6fef268ee1d8dc354a27', '/tool/office/pdf2Word/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2101, 'admin', FALSE, TRUE, ''),
(14, '表格合并', 'ToolOfficeExcelMerge', '/tool/office/merge', 12, 3, 'b8d978cf3d1e0914aa1cc175cea6c6c2', '/tool/office/excelMerge/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2102, 'admin', FALSE, TRUE, ''),
(15, '表格拆分', 'ToolOfficeExcelSplit', '/tool/office/split', 12, 3, '51ffc9b1886f777bfbd8d649f819cb13', '/tool/office/excelSplit/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2103, 'admin', FALSE, TRUE, ''),
(16, '表格历史', 'ToolOfficeExcelHistory', '/tool/office/history', 12, 3, '19b45123670ad06b20e905569f8c5a24', '/tool/office/excelHistory/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2104, 'admin', FALSE, TRUE, ''),
-- * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
--   > 知识平台[二级菜单]
(17, '知识平台', 'ToolSearch', '/tool/search', 11, 2, '52c4f504e2a4c20dba94c8b6a51bdfca', '/tool/search', FALSE, '', 'Shop', TRUE, FALSE, FALSE, 'MENU', TRUE, 2200, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(18, 'SQL仓库', 'ToolSearchSqlbase', '/tool/search/sqlbase', 17, 3, '282668ccf52cee4ff58e3dcb093fe1cb', '/tool/search/sqlbase/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2201, 'admin', FALSE, TRUE, ''),
(19, '问题检索', 'ToolSearchProbase', '/tool/search/probase', 17, 3, '07059a7d498655c21282f08f807d0251', '/tool/search/probase/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2202, 'admin', FALSE, TRUE, ''),
(20, '知识分享', 'ToolSearchShare', '/tool/search/share', 17, 3, '1fb353280f4bf05af34c7b971d5c9a2b', '/tool/search/share/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2203, 'admin', FALSE, TRUE, ''),
-- & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & & &
--   > 其他工具[二级菜单]
(21, '其他工具', 'ToolOther', '/tool/other', 11, 2, '86be6c29afcab6c8908e11b3ff238491', '/tool/other', FALSE, '', 'Opportunity', TRUE, FALSE, FALSE, 'MENU', TRUE, 2900, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(22, '羊毛工具', 'ToolOtherSheep', '/tool/other/sheep', 21, 3, '60a3e4bbef35c9144e36542ceccea545', '/tool/other/sheep/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2901, 'admin', FALSE, TRUE, ''),
(23, '暴力短信', 'ToolOtherViolent', '/tool/other/violent', 21, 3, '1c514c36f3a1da02b4a5c51afcd37a5e', '/tool/other/violent/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2902, 'admin', FALSE, TRUE, ''),
(24, '拓扑关系', 'ToolOtherTopology', '/tool/other/topology', 21, 3, '3f9d2be2825ca7c300b2e04c318d465d', '/tool/other/topology/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 2903, 'admin', FALSE, TRUE, ''),


-- 财务模块[一级菜单]
(25, '财务', 'Finance', '/finance', 1, 1, 'c482980d384a9d0e7bc39e1140270870', '/finance', FALSE, '', 'Coin', TRUE, FALSE, FALSE, 'MENU', TRUE, 3000, 'admin', FALSE, FALSE, ''),
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
--   > 驾驶舱[二级菜单]
(26, '驾驶舱', 'FinanceDesktop', '/finance/desktop', 25, 2, '1671a094d6ebc2fdf2bf3d5960344957', '/finance/desktop/index', FALSE, '', 'PieChart', TRUE, FALSE, FALSE, 'MENU', TRUE, 3100, 'admin', FALSE, FALSE, ''),
--   > 记账本[二级菜单]
(27, '记账本', 'FinanceCashBook', '/finance/cashbook', 25, 2, 'a1933b994fc52f72f6b2aa1c784a123a', '/finance/cashbook/index', FALSE, '', 'Notebook', TRUE, FALSE, FALSE, 'MENU', TRUE, 3200, 'admin', FALSE, FALSE, ''),
--   > 表格工具[二级菜单]
(28, '日常费用', 'FinanceDaily', '/finance/daily', 25, 2, '796e760873f7a3d8af311e7da970fa09', '/finance/daily', FALSE, '', 'Calendar', TRUE, FALSE, FALSE, 'MENU', TRUE, 3300, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(29, '收入来源', 'FinanceDailyIncome', '/finance/daily/income', 28, 3, '8892e032777d8ec0f2d276b10ff57f81', '/finance/daily/income/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 3301, 'admin', FALSE, TRUE, ''),
(30, '支出记录', 'FinanceDailyPay', '/finance/daily/pay', 28, 3, 'f4400db1e7d6e32527118a27e9d58cb6', '/finance/daily/pay/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 3302, 'admin', FALSE, TRUE, ''),
(31, '日常统计', 'FinanceDailyState', '/finance/daily/state', 28, 3, '1301092e5e41973a7e16580d38d8eec3', '/finance/daily/state/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 3303, 'admin', FALSE, TRUE, ''),


-- 日报模块[一级菜单]
(32, '日报', 'Diary', '/diary', 1, 1, 'edcf7eb3a7d5eab2be6688cb3e59fcee', '/diary', FALSE, '', 'Flag', TRUE, FALSE, FALSE, 'MENU', TRUE, 4000, 'admin', FALSE, FALSE, ''),
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
--   > 驾驶舱[二级菜单]
(33, '工作日报', 'DiaryWork', '/diary/work', 32, 2, '75bf5f6f679a0c19de96d02f73d81265', '/diary/work/index', FALSE, '', 'Sunny', TRUE, FALSE, FALSE, 'MENU', TRUE, 4001, 'admin', FALSE, FALSE, ''),
--   > 记账本[二级菜单]
(34, '随笔', 'DiaryJotter', '/diary/jotter', 32, 2, '212deeba5e5b83cb9535a59a9b997dd4', '/diary/jotter/index', FALSE, '', 'MoonNight', TRUE, FALSE, FALSE, 'MENU', TRUE, 4002, 'admin', FALSE, FALSE, ''),


-- 系统模块[一级菜单]
(35, '系统', 'System', '/system', 1, 1, 'a45da96d0bf6575970f2d27af22be28a', '/system', FALSE, '', 'HelpFilled', TRUE, FALSE, FALSE, 'MENU', TRUE, 10000, 'admin', FALSE, FALSE, ''),
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
--   > 系统维护[二级菜单]
(36, '系统维护', 'SystemOps', '/system/ops', 35, 2, '4059b0251f66a18cb56f544728796875', '/system/ops', FALSE, '', 'Operation', TRUE, FALSE, FALSE, 'MENU', TRUE, 10100, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(37, '部门架构', 'SystemOpsDepart', '/system/ops/depart', 36, 3, '1d17cb9923b99f823da9f5a16dc460e5', '/system/ops/depart/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10101, 'admin', FALSE, TRUE, ''),
(38, '头像管理', 'SystemOpsAvatar', '/system/ops/avatar', 36, 3, 'eafdc02f3b847285bf1815f55f1f4e46', '/system/ops/avatar/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10102, 'admin', FALSE, TRUE, ''),
(39, '系统日志', 'SystemOpsLog', '/system/ops/log', 36, 3, 'fa83d9352d3c8fab04893bbf60be7e06', '/system/ops/log/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10103, 'admin', FALSE, TRUE, ''),
(40, '任务中心', 'SystemOpsTask', '/system/ops/task', 36, 3, '0d5939c51f761fe1d7fe3c9409577a6f', '/system/ops/task/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10104, 'admin', FALSE, TRUE, ''),
(53, '缓存管理', 'SystemOpsRedis', '/system/ops/redis', 36, 3, '94ba664e9abb71b1c780297ebbdeb52e', '/system/ops/redis/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10105, 'admin', FALSE, TRUE, 'NEW'),
-- * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
--   > 系统维护[二级菜单]
(41, '系统配置', 'SystemConfig', '/system/config', 35, 2, 'a59948b9e45358eaaaa1b13d9cedc248', '/system/config', FALSE, '', 'SetUp', TRUE, FALSE, FALSE, 'MENU', TRUE, 10200, 'admin', FALSE, FALSE, ''),
(42, '参数配置', 'SystemConfigXtcs', '/system/config/xtcs', 41, 3, '01a048451007391f41a139858d9a9ac9', '/system/config/xtcs/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10201, 'admin', FALSE, TRUE, ''),
(43, '数据字典', 'SystemConfigDict', '/system/config/dict', 41, 3, 'ae4f23009c2738728e4ecd415cbd6167', '/system/config/dict/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10202, 'admin', FALSE, TRUE, ''),
(44, '报表配置', 'SystemConfigReport', '/system/config/report', 41, 3, '8607a3d3d8db823f68a24f335bf147d9', '/system/config/report/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10203, 'admin', FALSE, TRUE, ''),
(45, '后台API', 'SystemConfigApi', '/system/config/api', 41, 3, '4ae6c8f4429f7bacb050c9c980cf51d3', '/system/config/api/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10204, 'admin', FALSE, TRUE, ''),
-- * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
--   > 系统维护[二级菜单]
(46, '权限管理', 'SystemMain', '/system/main', 35, 2, '34e34c43ec6b943c10a3cc1a1a16fb11', '/system/main', FALSE, '', 'Lock', TRUE, FALSE, FALSE, 'MENU', TRUE, 10300, 'admin', FALSE, FALSE, ''),
--   >> [三级级菜单]
(47, '用户管理', 'SystemMainUser', '/system/main/user', 46, 3, '8f9bfe9d1345237cb3b2b205864da075', '/system/main/user/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10301, 'admin', FALSE, TRUE, ''),
(48, '角色管理', 'SystemMainRole', '/system/main/role', 46, 3, 'bbbabdbe1b262f75d99d62880b953be1', '/system/main/role/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10302, 'admin', FALSE, TRUE, ''),
(49, '菜单管理', 'SystemMainMenu', '/system/main/menu', 46, 3, 'b61541208db7fa7dba42c85224405911', '/system/main/menu/index', FALSE, '', '', TRUE, FALSE, FALSE, 'MENU', TRUE, 10303, 'admin', FALSE, TRUE, ''),


-- 个人中心[一级菜单]
(50, '设置', 'Setter', '/setter', 1, 1, '130bdeec588552954b9e3bea0ef364b2', '/setter', FALSE, '', 'Setting', TRUE, FALSE, FALSE, 'MENU', TRUE, 11000, 'admin', FALSE, FALSE, ''),
--   > [二级菜单]
(51, '个人中心', 'SetterProfile', '/setter/profile', 50, 2, 'cce99c598cfdb9773ab041d54c3d973a', '/setter/profile/index', FALSE, '', 'User', TRUE, FALSE, FALSE, 'MENU', TRUE, 11001, 'admin', FALSE, TRUE, ''),
(52, '系统向导', 'SetterGuide', '/setter/guide', 50, 2, '6602bbeb2956c035fb4cb5e844a4861b', '/setter/guide/index', FALSE, '', 'Guide', TRUE, FALSE, FALSE, 'MENU', TRUE, 11002, 'admin', FALSE, TRUE, '');
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-系统参数
-- create table && index
DROP TABLES IF EXISTS `xtb_xtcs`;
CREATE TABLE `xtb_xtcs`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `key` varchar(35) NOT NULL COMMENT '参数KEY（大写）',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `class` varchar(35) COMMENT '参数分类',
    `type` varchar(35) COMMENT '参数类型',
    `remark` varchar(55) COMMENT '参数说明',
    `value` varchar(255) COMMENT '参数值',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `lock` bool default False COMMENT '锁定状态：1锁定；0非锁定',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_xtcs_md5_index`(`md5`) USING HASH COMMENT 'md5唯一索引'
) COMMENT='系统表-系统参数';

delete from xtb_xtcs;

insert into xtb_xtcs(`key`, `md5`, `remark`, `value`, `type`, `class`, `create_rtx`, `lock`, `status`, `order_id`) VALUES
('ADMIN-DATA-AUTHORITY', '6cfc35fda5cebaa3d39afa1a438a0e27', '管理员数据权限用户列表', 'a1,b2,c3', 'VALUE', 'SYSTEM', 'admin', False, False, 1),
('REDIS-CACHE-EXPIRE', '4b8edc2094cb917ecb179453e9e472d7', 'Redis数据缓存时间，单位为秒，默认为4小时', '14400',  'VALUE', 'SYSTEM', 'admin', False, False, 2),
('USER-DEFAULT-PASSWORD', '2560983a81db89c5f8ac7bc59ceec23e', '用户管理：默认密码', 'abcd1234@',  'VALUE',  'SYSTEM','admin', False, False, 3),
('USER-DEFAULT-AVATAR', 'ef2cee999bde28a0f2b2485127d8a389', '用户管理：默认头像', 'http://2lstore.pygo.space/templates/default.png',  'FILE', 'SYSTEM', 'admin', False, False, 4),
('USER-IMPORT-URL', '8c303643ae592c91ed5a7c45cd030fc1', '用户管理：上传默认模板URL地址', 'http://2lstore.pygo.space/templates/系统用户批量导入模板V1.0.xlsx',  'FILE', 'SYSTEM', 'admin', False, False, 5),
('UPLOAD-FILE-MAX', '19a7fd901645cd10a0de9b495d1f6088', '文件上传最大文件数量', '15', 'VALUE', 'DEFAULT', 'admin', False, False, 6),
('UPLOAD-AVATAR-SIZE-MAX', 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6', '图片上传大小（单位：MB）', '5', 'VALUE', 'DEFAULT', 'admin', False, False, 7),
('UPLOAD-FILE-SIZE-MAX', 'f9e8d7c6b5a4s3d2f1g0h9j8k7l6m5n4', '文件上传大小（单位：MB）', '50', 'VALUE', 'DEFAULT', 'admin', False, False, 8),
('UPLOAD-PDF-PAGE-MAX', '13fb6fd059783f4992a6e178e09218cb', 'PDF文件上传最大页数', '500', 'VALUE', 'DEFAULT', 'admin', False, False, 9),
('SYSTEM-TITLE', '1700a58b93fe99d9edf8eec318737f1e', '系统登录页信息展示：系统标题', '智行工具平台', 'VALUE', 'DEFAULT', 'admin', False, False, 10),
('SYSTEM-VERSION', '7bf8a92528d9e53f020bb24d80bfb967', '系统登录页信息展示：系统版本', '1.1.2', 'VALUE', 'DEFAULT', 'admin', False, False, 11),
('SYSTEM-FEATURE', 'c827459d2ee5da92adfd826355588039', '系统登录页信息展示：系统特色', '定制化 / 高性能 / 精优雅 / 智运营', 'VALUE', 'DEFAULT', 'admin', False, False, 12),
('SYSTEM-SUMMARY', 'b48ef16d13363753454a38b1ccf255a4', '系统登录页信息展示：系统简述', '智慧前行，合适的工具能让复杂变简单、让重复变高效。总有一款，让工作更轻松，助你提质增效，把时间留给更有价值的事。', 'VALUE', 'DEFAULT', 'admin', False, False, 13),
('SYSTEM-FAVICON-ICON', '1891ea86f89e5c9de43d7ffb64376409', '系统FAVICON图标文件配置：缩略图ICO格式', 'http://2lstore.pygo.space/templates/logo_z.ico', 'FILE', 'DEFAULT', 'admin', False, False, 14),
('SYSTEM-LOGO-ICON', 'cac2fa999e2ed5057f28f2e979b52f28', '系统LOGO图标文件配置：建议无背景图片PNG', 'http://2lstore.pygo.space/templates/logo_z.png', 'FILE', 'DEFAULT', 'admin', False, False, 15),
('SYSTEM-LOADING-ICON', '47b4c3a1ad843329bd29ae81ad1cbfb3', '系统刷新图标文件配置：建议使用阿里矢量图标库（https://www.iconfont.cn/）', 'http://2lstore.pygo.space/templates/loading-hamburger.png', 'FILE', 'DEFAULT', 'admin', False, False, 16),
('HOME-TIP-MORNING', '16d037c51df631d8c4260f04bdbee199', '系统登录温馨提示：凌晨6点～中午12点', '希望您有一个元气满满的早晨，充满动力地开始新的一天，加油哦！', 'VALUE', 'DEFAULT', 'admin', False, False, 17),
('HOME-TIP-NOON', 'a6856a3069a3fcb0201dd43a8cc382f0', '系统登录温馨提示：中午12点～下午14点', '忙碌了一上午，确实应该适当休息一下，记得按时吃午饭，补充能量才能更好地完成下午的工作！', 'VALUE', 'DEFAULT', 'admin', False, False, 18),
('HOME-TIP-AFTERNOON', 'a262837654996d535aa3f3790a6eba4f', '系统登录温馨提示：下午14点～下午18点', '下午是继续推进各项任务的好时间，保持专注和效率，希望您能够保持良好的状态，顺利完成每一天的目标！', 'VALUE', 'DEFAULT', 'admin', False, False, 19),
('HOME-TIP-NIGHT', '2cb3bb4adb5d010267204a7effd2c8da', '系统登录温馨提示：下午18点～凌晨6点', '一天的努力即将结束，回顾今天的成就，为明天做好准备。别忘了放松一下自己，享受美好的夜晚时光，睡觉要有好梦。', 'VALUE', 'DEFAULT', 'admin', False, False, 20),
('AVATAR-ROW-COUNT', '8f14e45fceea167a5a36dedd4bea2543', '用户头像列表每页显示数量', '6', 'VALUE', 'SYSTEM', 'admin', False, False, 21),
('SALARY-DTALK-FILE-URL', 'e10adc3949ba59abbe56e057f20f883e', '钉钉通知模板下载', 'http://2lstore.pygo.space/2templates/钉钉消息通知模板V1.0.xlsx', 'FILE', 'SALARY', 'admin', False, False, 22),
('SALARY-QYWX-FILE-URL', '25f9e794323b453885f5181f1b624d0b', '企业微信通知模板下载', 'http://2lstore.pygo.space/templates/企业微信消息通知模板V1.0.xlsx', 'FILE', 'SALARY', 'admin', False, False, 23),
('SALARY-EMAIL-FILE-URL', '7d0ac92c56361949d099dd9337c975e7', '邮箱通知模板下载', 'http://2lstore.pygo.space/templates/邮件消息通知模板V1.0.xlsx', 'FILE', 'SALARY', 'admin', False, False, 24),
('SALARY-DTALK-ROBOT', '7df424f3c47c469c8bece5ccd7b89ed6', '钉钉机器人配置说明手册', 'https://open.dingtalk.com/document/dingstart/configure-the-robot-application', 'VALUE', 'SALARY', 'admin', False, False, 25),
('SALARY-QYWX-ROBOT', '046eb386e00548e29bc67bc20702d520', '企业微信机器人配置说明手册', 'https://developer.work.weixin.qq.com/document/path/101805', 'VALUE', 'SALARY', 'admin', False, False, 26),
('SALARY-EMAIL-SERVICE', '51cb01c74b7abcf24c78aa31fc5656b4', '邮箱服务器配置说明手册', 'https://mail.163.com/mailhelp/client.htm', 'VALUE', 'SALARY', 'admin', False, False, 27),
('PDF-TO-WORD-TIMEOUT', '47633d2727c83cae1c514daa87b9bdbf', 'PDF转WORD设置超时时长（单位：秒）', '300', 'VALUE', 'TOOL', 'admin', False, False, 28);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- CSB_ENUM_EKY 枚举Key表
-- create table && index
DROP TABLES IF EXISTS `csb_enum_key`;
CREATE TABLE `csb_enum_key`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `key` varchar(35) NOT NULL COMMENT '枚举KEY值RTX-ID',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `value` varchar(35) COMMENT '枚举说明',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `lock` bool default False COMMENT '锁定状态：1锁定；0非锁定',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `index_id`(`id`) USING HASH COMMENT 'id索引'
) COMMENT='参数表-枚举Key表';

delete from csb_enum_key;

insert into csb_enum_key(`key`, `md5`, `value`, `lock`, `status`, `create_rtx`, `order_id`) VALUES
('bool-type', '5886ecb16dfd303f97ef685f943f4735', '布尔', False, False, 'admin', 1),
('xtcs-class', 'e7417255d51734f70887edc40b0109d9', '系统参数分类', False, False, 'admin', 2),
('xtcs-type', '8621ffdbc5698829397d97767ac13db3', '系统参数类型', False, False, 'admin', 3),
('xtbb-field-fixed', '3f9a8c2b7e1d4f6a5c8e2b9d7a3f1c4e', '报表字段固定状态', False, False, 'admin', 4),
('xtbb-field-type', 'a7d2f9e4c1b8a3d6f5e2c9b7a4d1f8e3', '报表字段类型', False, False, 'admin', 5),
('xtbb-field-align', 'e3b0c44298fc1c149afbf4c8996fb924', '报表字段对齐方式', False, False, 'admin', 6),
('download-select', 'ccf0ffc2e43a2bc62cb89b69834ad0ce', '表格下载方式', False, False, 'admin', 7),
('download-format', '894b127df244af241341d04ae290fdcf', '表格下载格式', False, False, 'admin', 8),
('menu-type', 'e32c70446571ce05a25702889c56cbac', '菜单类型', False, False, 'admin', 9),
('menu-level', 'cde5d071f0b5bbb56033121304b6604a', '菜单级别', False, False, 'admin', 10),
('api-type', 'ddf8dac28ba9f6a1d86d2b79b6e9cbe9', '请求类型', False, False, 'admin', 11),
('task-status', 'a4115b287aab1804586eb9390841ab6b', '任务状态', False, False, 'admin', 12),
('sex-type', 'ce765ac3af6fc7823db049d70b3aa33d', '用户性别', False, False, 'admin', 13),
('avatar-type', '7f3a9c2e1b8d4f6a0c5e9b2d7a1f3c8e', '头像类别', False, False, 'admin', 14),
('redis-match', 'f4722fc556c2837ca6afc1f5aeb380a7', 'Redis缓存匹配方式', False, False, 'admin', 15),
('salary-title-level', 'dc749f934e65c1ab58c8f0156f78f19a', '工资消息标题级别', False, False, 'admin', 16),
('salary-table-direction', '2f76dca0bd2c77f765ec8fead2b363f9', '工资消息表格方向', False, False, 'admin', 17);


-- CSB_ENUM_VALUE枚举 Value表
-- create table && index
DROP TABLES IF EXISTS `csb_enum_value`;
CREATE TABLE `csb_enum_value`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(35) NOT NULL COMMENT '枚举子集对应的key（csb_enum_key）',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `key` varchar(35) NOT NULL COMMENT '枚举VALUE值RTX-ID',
    `value` varchar(35) COMMENT '枚举子集对应的value',
    `remark` text COMMENT '枚举子集对应的value说明',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `lock` bool default False COMMENT '锁定状态：1锁定；0非锁定',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `index_id`(`id`) USING HASH COMMENT 'id索引'
) COMMENT='参数表-枚举Value表';

delete from csb_enum_value;

insert into csb_enum_value(`name`, `md5`, `key`, `value`, `remark`, `lock`, `status`, `create_rtx`, `order_id`) VALUES
('bool-type', '9a5f13cb385c7fa20c2242a657896aca', 'Y', '是', '布尔枚举值：YES', False, False, 'admin', 1),
('bool-type', '771e7a50ad44f434ef93958fb9a1a8aa', 'N', '否', '布尔枚举值：NO', False, False, 'admin', 2),
('xtcs-class', '399ea2bb5122b3920cbf1bbc781e5b09 ', 'DEFAULT', '默认', '参数分类：默认分类', False, False, 'admin', 1),
('xtcs-class', '80e697a85b56222820b1a0b33901fa84 ', 'SETTER', '设置', '参数分类：设置模块', False, False, 'admin', 2),
('xtcs-class', '1d1e7052c3707b3ebffe1e957027dcd8', 'SYSTEM', '系统', '参数分类：系统模块', False, False, 'admin', 3),
('xtcs-class', 'ae078ea3790a8787cd099d52a7ac3b33', 'TOOL', '工具', '参数分类：工具模块', False, False, 'admin', 4),
('xtcs-class', 'e5e7f7a389a541e7c4238332af056cc0', 'SALARY', '工资', '参数分类：工资模块', False, False, 'admin', 5),
('xtcs-class', '8e44146b7f2feb562aba1d43bbf209df', 'FINANCE', '财务', '参数分类：财务模块', False, False, 'admin', 6),
('xtcs-type', 'd8578edf8458ce06fbc5bb76a58c5ca4 ', 'VALUE', '值', '参数类型：值', False, False, 'admin', 1),
('xtcs-type', '7d793037a0760186574b0282f2f435e7', 'FILE', '文件', '参数类型：文件', False, False, 'admin', 2),
('xtcs-type', 'e10adc3949ba59abbe56e057f20f883e', 'OTHER', '其他', '参数类型：其他', True, False, 'admin', 3),
('sex-type', '228708a5966408d2dbd19f1976270223', 'NO', '保密', '性别枚举值：NO', False, False, 'admin', 1),
('sex-type', '63889cfb9d3cbe05d1bd2be5cc9953fd', 'M', '男', '性别枚举值：Male', False, False, 'admin', 2),
('sex-type', '1f856b81d54a3c3f966336f54f59576a', 'F', '女', '性别枚举值：Female', False, False, 'admin', 3),
('download-select', 'bc1c7c26bfeac3a75a5a07a9926b8d08', 'ALL', '全部数据', '表格下载方式 > 全部数据', False, False, 'admin', 1),
('download-select', 'ced53e5b8a5f4835eaf895b966d02fd9', 'SELECT', '选择数据', '表格下载方式 > 已选择数据', False, False, 'admin', 2),
('download-format', '48a12305af5c8e87edefaeaf8b139bda', '.xls', '.xls', '表格下载文件保存格式 > .xls', False, False, 'admin', 1),
('download-format', '7078549a73f443430b655112015b3f91', '.xlsx', '.xlsx', '表格下载文件保存格式 > .xlsx', False, False, 'admin', 2),
('menu-type', 'de11acf0945e056b6111df2344b61e56', 'MENU', '菜单', '菜单类型 > 菜单', False, False, 'admin', 1),
('menu-type', '3d26943e03fc06d7942bb94e2768cdd1', 'LINK', '链接', '菜单类型 > 链接', False, False, 'admin', 2),
('menu-type', '989708ebdc1349a0ecb161bce861e6ba', 'BUTTON', '按钮', '菜单类型 > 按钮', True, False, 'admin', 3),
('menu-level', 'd000c56ed7f06f4ab0e49749ff9e7219', '0', '根目录', '菜单级别 > 根目录', False, False, 'admin', 1),
('menu-level', 'fae5bfbcfdebe7d1a522fd2d10c91284', '1', '一级菜单', '菜单级别 > 一级菜单', False, False, 'admin', 2),
('menu-level', '7da62425a607c5fc8d0e5f4d07875a1f', '2', '二级菜单', '菜单级别 > 二级菜单', False, False, 'admin', 3),
('menu-level', '2d86b6dc56da98dc0eb1f35ebf3bbda1', '3', '三级菜单', '菜单级别 > 三级菜单', False, False, 'admin', 4),
('menu-level', 'dd521a6f75a7145e327abf945c588acf', '4', '四级菜单', '菜单级别 > 四级菜单', True, False, 'admin', 5),
('menu-level', 'be1be8e2be606888227b2a18393b6cd9', '5', '五级菜单', '菜单级别 > 五级菜单', True, False, 'admin', 6),
('menu-level', '3910b181c2b6541537424984a885180a', '6', '六级菜单', '菜单级别 > 六级菜单', True, False, 'admin', 7),
('menu-level', '6a585ff1b9247fc7ac701d51bc735dc8', '7', '七级菜单', '菜单级别 > 七级菜单', True, False, 'admin', 8),
('menu-level', 'f54c2a67f5981f11ea34d7326b5eae87', '8', '八级菜单', '菜单级别 > 八级菜单', True, False, 'admin', 9),
('menu-level', '72a2e1da9e70462d8f31cc139147a9d9', '9', '九级菜单', '菜单级别 > 九级菜单', True, False, 'admin', 10),
('menu-level', '896e19f6470e5bfc60ba1d2a6ac8e4f1', '10', '十级菜单', '菜单级别 > 十级菜单', True, False, 'admin', 11),
('api-type', '6e0902c24a7c2ba5eff38c893288454f', 'POST', 'POST', 'API接口操作类型 > 新增', False, False, 'admin', 1),
('api-type', '055360b96a9712758ba22cea8cb4cda0', 'DELETE', 'DELETE', 'API接口操作类型 > 删除', False, False, 'admin', 2),
('api-type', '42c142615a0f68e436d8f6021d566ec2', 'PUT', 'PUT', 'API接口操作类型 > 修改', False, False, 'admin', 3),
('api-type', 'cba31eaae518a4695c40d22f87812072', 'GET', 'GET', 'API接口操作类型 > 查询', False, False, 'admin', 4),
('api-type', 'de77797d9f646e2055e7d6e08b6421d3', 'OTHER', 'OTHER', 'API接口操作类型 > 其他', False, False, 'admin', 5),
('task-status', 'f6c92121b95675feb64d8bf785859f2f', 'SUCCESS', '成功', '任务状态 > 成功', False, False, 'admin', 1),
('task-status', '9b3bd908456381af4ef69f98f9810846', 'FAILURE', '失败', '任务状态 > 失败', False, False, 'admin', 2),
('task-status', '85a78a1c4bfc5ad70a542c0e32c43026', 'WORKING', '执行中', '任务状态 > 执行中', False, False, 'admin', 3),
('xtbb-field-fixed', 'b5e8c1a4d7f2e9b6c3a8d5f1e4b7c2a9', 'left', '左固定', '系统报表字段固定状态 > 左固定', False, False, 'admin', 1),
('xtbb-field-fixed', 'c8f1a5d9e2b6c3f7a4d8e1b5c9f2a6d3', 'right', '右固定', '系统报表字段固定状态 > 右固定', False, False, 'admin', 2),
('xtbb-field-type', 'd4b7e1a8c5f2d9b6e3a7c4f1d8b5e2a9', 'string', '字符串', '系统报表字段类型 > 字符串', False, False, 'admin', 1),
('xtbb-field-type', 'e2a6c9f3b7d1e5a8c4f2b6d9e3a7c1f5', 'integer', '整数', '系统报表字段类型 > 整数', False, False, 'admin', 2),
('xtbb-field-type', 'f7b3d8a2c6e1f9b5d4a8c2e6f3b7d1a9', 'number', '浮点数', '系统报表字段类型 > 浮点数', False, False, 'admin', 3),
('xtbb-field-type', 'a1c5e9b3d7f2a6c4e8b1d5f9a3c7e2b6', 'boolean', '布尔值', '系统报表字段类型 > 布尔值', False, False, 'admin', 4),
('xtbb-field-type', 'b8d2f6a1c5e9b3d7f4a8c2e6b1d5f9a3', 'boolean_text', '布尔文本', '系统报表字段类型 > 布尔文本', False, False, 'admin', 5),
('xtbb-field-type', 'c3e7a1b5d9f2c6e4a8b1d5f9c3e7a2b6', 'datetime', '日期时间', '系统报表字段类型 > 日期时间', False, False, 'admin', 6),
('xtbb-field-type', 'd9b5e2a8c4f1d7b3e6a2c9f5d1b8e4a7', 'date', '日期', '系统报表字段类型 > 日期', False, False, 'admin', 7),
('xtbb-field-type', 'e5c1a7d3f9b6e2a8c4d1f7b3e9a5c2d8', 'time', '时间', '系统报表字段类型 > 时间', False, False, 'admin', 8),
('xtbb-field-type', 'f1d7b3e9a5c2f8d4b1e7a3c9f5d2b8e4', 'timestamp', '时间戳', '系统报表字段类型 > 时间戳', False, False, 'admin', 9),
('xtbb-field-type', 'a8c4e1b7d3f9a5c2e8b4d1f7a3c9e6b2', 'list', '列表', '系统报表字段类型 > 列表', False, False, 'admin', 10),
('xtbb-field-type', 'b4d1f7a3c9e6b2d8f5a1c7e3b9d6f2a8', 'dict', '字典', '系统报表字段类型 > 字典', False, False, 'admin', 11),
('xtbb-field-type', 'c9e6b2d8f5a1c7e3b9d6f2a8c4e1b7d3', 'split_list', '拆分列表', '系统报表字段类型 > 拆分列表', False, False, 'admin', 12),
('xtbb-field-type', 'd6f2a8c4e1b7d3f9a5c2e8b4d1f7a3c9', 'user_status_text', '用户状态文本', '系统报表字段类型 > 用户状态文本', False, False, 'admin', 13),
('xtbb-field-type', 'e3b9d6f2a8c4e1b7d3f9a5c2e8b4d1f7', 'lock_text', '锁定文本', '系统报表字段类型 > 锁定文本', False, False, 'admin', 14),
('xtbb-field-type', 'fd68ef3d3d7fef3ba13fa9aab9b937b1', 'enum_text', '枚举文本', '系统报表字段类型 > 持定文本', False, False, 'admin', 15),
('xtbb-field-type', 'd1e6fec1c57abc81bdda2464eeec9842', 'file_url', '文件下载地址', '系统报表字段类型 > 文件下载地址', False, False, 'admin', 16),
('xtbb-field-align', 'e3b0c44298fc1c149afbf4c8996fb924', 'center', '居中对齐', '系统报表字段对齐方式 > 居中对齐', False, False, 'admin', 1),
('xtbb-field-align', '5d41402abc4b2a76b9719d911017c592', 'left', '左对齐', '系统报表字段对齐方式 > 左对齐', False, False, 'admin', 2),
('xtbb-field-align', '6f1ed002ab5595859014ebf0951522d9', 'right', '右对齐', '系统报表字段对齐方式 > 右对齐', False, False, 'admin', 3),
('avatar-type', 'a1b2c3d4e5f60718293a4b5c6d7e8f90', 'PORTRAIT', '人物', '头像类别：人物肖像（真人照片、自拍等）', False, False, 'admin', 1),
('avatar-type', 'b2c3d4e5f60718293a4b5c6d7e8f901a', 'LANDSCAPE', '风景', '头像类别：自然风景（山川、湖海、天空等）', False, False, 'admin', 2),
('avatar-type', 'c3d4e5f60718293a4b5c6d7e8f901a2b', 'ANIMAL', '动物', '头像类别：动物（宠物、野生动物等）', False, False, 'admin', 3),
('avatar-type', 'd4e5f60718293a4b5c6d7e8f901a2b3c', 'ANIME', '动漫', '头像类别：动漫/二次元形象', False, False, 'admin', 4),
('avatar-type', 'e5f60718293a4b5c6d7e8f901a2b3c4d', 'CARTOON', '卡通', '头像类别：卡通形象（Q版、插画等）', False, False, 'admin', 5),
('avatar-type', 'f60718293a4b5c6d7e8f901a2b3c4d5e', 'ABSTRACT', '抽象', '头像类别：抽象图形、几何、艺术化图案', False, False, 'admin', 6),
('avatar-type', '0718293a4b5c6d7e8f901a2b3c4d5e6f', 'TEXT', '文字', '头像类别：文字/字母/标语类头像', False, False, 'admin', 7),
('avatar-type', '18293a4b5c6d7e8f901a2b3c4d5e6f70', 'OBJECT', '物品', '头像类别：物品、静物（车、花、食物等）', False, False, 'admin', 8),
('avatar-type', '293a4b5c6d7e8f901a2b3c4d5e6f7081', 'GAME', '游戏', '头像类别：游戏角色/游戏截图', False, False, 'admin', 9),
('avatar-type', '4b5c6d7e8f901a2b3c4d5e6f708192a3', 'ARCHITECTURE', '建筑', '头像类别：建筑/城市景观（楼宇、桥梁、地标等）', False, False, 'admin', 10),
('avatar-type', '5c6d7e8f901a2b3c4d5e6f708192a3b4', 'FOOD', '美食', '头像类别：美食餐饮（菜肴、甜点、饮品等）', False, False, 'admin', 11),
('avatar-type', '6d7e8f901a2b3c4d5e6f708192a3b4c5', 'PLANT', '植物', '头像类别：植物花卉（花草、树木、多肉等）', False, False, 'admin', 12),
('avatar-type', '7e8f901a2b3c4d5e6f708192a3b4c5d6', 'VEHICLE', '交通工具', '头像类别：交通工具（汽车、飞机、船只等）', False, False, 'admin', 13),
('avatar-type', '3a4b5c6d7e8f901a2b3c4d5e6f708192', 'OTHER', '其他', '头像类别：其他未归类的头像', False, False, 'admin', 14),
('redis-match', '65ced1c77e36284d24f838579921a53c', 'prefix', '前缀匹配', '按key前缀匹配', FALSE, FALSE, 'admin', 1),
('redis-match', '1ceea6140924d190ba58018a092ec59f', 'pattern', '通配符匹配', '支持*和?通配符', FALSE, FALSE, 'admin', 2),
('redis-match', 'cfe5cfd0fd98921cbef328468d9bb35c', 'regex', '正则匹配', '按正则表达式匹配', FALSE, FALSE, 'admin', 3),
('salary-title-level', 'ba6cbe35e93d9a1b360c79d72466192f', '#', '一级标题', '工资模块标题级别：一级标题', FALSE, FALSE, 'admin', 1),
('salary-title-level', 'c255a22d2d1b05166941c830e66bd3c8', '##', '二级标题', '工资模块标题级别：二级标题', FALSE, FALSE, 'admin', 2),
('salary-title-level', '2b0375729250176cd8f1c262ffaf99f2', '###', '三级标题', '工资模块标题级别：三级标题', FALSE, FALSE, 'admin', 3),
('salary-title-level', '4ccdbf16bb73c8a1d232ff89ec19bcb8', '####', '四级标题', '工资模块标题级别：四级标题', FALSE, FALSE, 'admin', 4),
('salary-title-level', '9d601b98a5ee3c4d6a69edbef133a34b', '#####', '五级标题', '工资模块标题级别：五级标题', FALSE, FALSE, 'admin', 5),
('salary-title-level', '94a8f883b70d6ee5001c205091b78eb7', '######', '六级标题', '工资模块标题级别：六级标题', FALSE, FALSE, 'admin', 6),
('salary-table-direction', '7d3196108431f4f33edb6c55bfff4c6f', 'ROW', '横向', '工资消息表格方向：横向展示', FALSE, FALSE, 'admin', 1),
('salary-table-direction', '447a81dd091a462687646fb6ff476239', 'COLUMN', '纵向', '工资消息表格方向：纵向展示', FALSE, FALSE, 'admin', 2);































('excel-type', 'ecf0b1978b354bfcf243ef316c252101', '1', '合并', '表格处理方式 > 合并', 1, 'admin', 1),
('excel-type', '67128fcae7732df36a12e6e760aa39c7', '2', '拆分', '表格处理方式 > 拆分', 1, 'admin', 2),
('excel-split-store', '37ca191a1f70223c75c002fe80066a79', '1', '多表一Sheet', '表格拆分 > 存储方式 > 多表一Sheet', 1, 'admin', 1),
('excel-split-store', '1cf44e3c01b8c185e829a912375c3d88', '2', '一表多Sheet', '表格拆分 > 存储方式 > 一表多Sheet', 1, 'admin', 2),
('excel-num', 'ed6bfec14176d9717f16049ceaef1997', '1', '行', '表格拆分 > 拆分方式 > 行', 1, 'admin', 1),
('excel-num', '41a761bd675bda3f95fabb16987675e9', '2', '列', '表格拆分 > 拆分方式 > 列', 1, 'admin', 2),

('file-type', '9086ab2a079b27a89e959a7588063e13', '1', 'WORD', '文件类型 > WORD文档', 1, 'admin', 1),
('file-type', 'f65e091a48c00c5439e6bf536b35c03a', '2', 'EXCEL', '文件类型 > EXCEL表格', 1, 'admin', 2),
('file-type', 'd9e8eab4ac9e4dba2d7798b64a335e36', '3', 'PPT', '文件类型 > PPT演示文稿', 1, 'admin', 3),
('file-type', 'b3e251df695d0d1381f356c9a2de6f81', '4', '文本', '文件类型 > 文本文件', 1, 'admin', 4),
('file-type', 'e88041819de93ea5fe50d02816b6d443', '5', 'PDF', '文件类型 > PDF文件', 1, 'admin', 5),
('file-type', '8ba23dbd99ce1fd1721848806f396a2d', '99', '其他', '文件类型 > 其他类型文件', 1, 'admin', 6),


('qywx-type', '882c0c19dbc420c129e696532e75f027', 'text', '文本消息', '企业微信消息类型 > 文本消息', 1, 'admin', 1),
('qywx-type', '3fc72ebfbc1cccb57c0be9755cd05a6a', 'image', '图片消息', '企业微信消息类型 > 图片消息', 1, 'admin', 2),
('qywx-type', 'f93a4f42766340e21d84d117f0e8ee2b', 'voice', '语音消息', '企业微信消息类型 > 语音消息', 1, 'admin', 3),
('qywx-type', '88f8a7b7e659c25e1168830587273a95', 'video', '视频消息', '企业微信消息类型 > 视频消息', 1, 'admin', 4),
('qywx-type', '6bb6b85b36e06aeb31ecfe7ab1f4d894', 'file', '文件消息', '企业微信消息类型 > 文件消息', 1, 'admin', 5),
('qywx-type', 'b4fd5e4d7e033fe6c022d9d9237efd17', 'textcard', '文本卡片消息', '企业微信消息类型 > 文本卡片消息', 0, 'admin', 6),
('qywx-type', '259225b177117c2f44b39de0ae3d3457', 'news', '图文消息', '企业微信消息类型 > 图文消息', 0, 'admin', 7),
('qywx-type', 'febc81425c4542429956d7cf3477bb46', 'markdown', 'markdown消息', '企业微信消息类型 > markdown消息', 1, 'admin', 9),
('qywx-type', '88e59bdf04e4843ca649e33f7872bcbb', 'miniprogram_notice', '小程序通知消息', '企业微信消息类型 > 小程序通知消息', 0, 'admin', 10),
('qywx-type', 'd046e3333d903c8962e927571660452f', 'template_card@text_notice', '模板卡片消息 > 文本通知型', '企业微信消息类型 > 模板卡片消息 > 文本通知型', 0, 'admin', 11),
('qywx-type', '4da311801e0c3b85161223855540be41', 'mpnews', '多图文消息', '企业微信消息类型 > 多图文消息', 0, 'admin', 8),
('qywx-type', '684fb803a898eeb2497c6b5e6921e0b6', 'template_card@news_notice', '模板卡片消息 > 图文展示型', '企业微信消息类型 > 模板卡片消息 > 图文展示型', 0, 'admin', 12),
('qywx-type', '1848b73595df91d0c29cdf5127897040', 'template_card@button_interaction', '模板卡片消息 > 按钮交互型', '企业微信消息类型 > 模板卡片消息 > 按钮交互型', 0, 'admin', 13),
('qywx-type', '16bef9b5ef7a95422d8b355714e92367', 'template_card@vote_interaction', '模板卡片消息 > 投票选择型', '企业微信消息类型 > 模板卡片消息 > 投票选择型', 0, 'admin', 14),
('qywx-type', 'a805e896e02b83115987743cff27d507', 'template_card@multiple_interaction', '模板卡片消息 > 多项选择型', '企业微信消息类型 > 模板卡片消息 > 多项选择型', 0, 'admin', 15),

('db-type', '01a9bf972fa7c09be40d08d668419da1', 'DB2', 'DB2', '数据库类型 > 关系型数据库 > DB2', 1, 'admin', 1),
('db-type', 'c555fd735b52b0f37cba6616f5f584d2', 'Oracle', 'Oracle', '数据库类型 > 关系型数据库 > Oracle', 1, 'admin', 2),
('db-type', '2f7bde83268fab2083719214e29f620c', 'MySQL', 'MySQL', '数据库类型 > 关系型数据库 > MySQL', 1, 'admin', 3),
('db-type', '086fa1c6e5790ed66183907e975f8ac1', 'SqlServer', 'SqlServer', '数据库类型 > 关系型数据库 > SqlServer', 1, 'admin', 4),
('db-type', 'c995768c30121e6171909886effc2bd2', 'SQLite', 'SQLite', '数据库类型 > 关系型数据库 > SQLite', 1, 'admin', 5),
('db-type', 'ae6725e88e8fab0f5d26dc87f785f0a8', 'PostgreSQL', 'PostgreSQL', '数据库类型 > 关系型数据库 > PostgreSQL', 1, 'admin', 6),
('db-type', '4e0d61664feab705c27a1a07eb304ac5', 'Redis', 'Redis', '数据库类型 > 非关系型数据库 > Redis', 1, 'admin', 7),
('db-type', '358841380e96a757c6293278a1e76528', 'Memcache', 'Memcache', '数据库类型 > 非关系型数据库 > Memcache', 1, 'admin', 8),
('db-type', 'ae5816aea7485d94c4bf782e8f9fa2c7', 'MongoDb', 'MongoDb', '数据库类型 > 非关系型数据库 > MongoDb', 1, 'admin', 9),
('db-type', 'c9c0821ca988ca2fd7c8c10d9198058f', 'HBase', 'HBase', '数据库类型 > 非关系型数据库 > HBase', 1, 'admin', 10),
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- xtb_user_task 系统表-用户任务表
-- create table && index
DROP TABLES IF EXISTS `xtb_user_task`;
CREATE TABLE `xtb_user_task`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `api` varchar(55) NOT NULL COMMENT 'API接口名称',
    `name` varchar(55) NOT NULL COMMENT '文件名称',
    `data` varchar(35) NOT NULL COMMENT '数据下载类型',
    `md5` varchar(64) NOT NULL COMMENT '唯一标识：MD5-ID',
    `task` varchar(35) NOT NULL COMMENT '任务状态：success failure working',
    `cost` decimal(10, 4) COMMENT '任务数据运行时间',
    `create_rtx` varchar(35) COMMENT '创建用户',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_user_task_md5_index`(`md5`) USING HASH COMMENT 'md5唯一索引'
) COMMENT='系统表-用户任务表';
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-用户部门表
-- create xtb_department
DROP TABLES IF EXISTS `xtb_department`;
CREATE TABLE `xtb_department`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(30) NOT NULL COMMENT '部门名称',
    `md5` varchar(64) NOT NULL COMMENT '唯一标识：MD5-ID',
    `description` text COMMENT '部门描述',
    `pid` int NOT NULL DEFAULT 1 COMMENT '上级部门ID',
    `leaf` boolean DEFAULT False COMMENT '是否为叶子节点，如果为True不允许有子节点，默认为False',
    `lock` boolean DEFAULT False COMMENT '是否锁定，如果为True为锁定，默认为False',
    `level` int NOT NULL DEFAULT 1 COMMENT '部门层级，默认为1级',
    `dept_path` varchar(254) NULL COMMENT '部门名称全路径，用>进行分割',
    `manage_rtx` varchar(254) COMMENT '部门主管rtx-id，多用户，用英文,分割',
    `create_rtx` varchar(35) COMMENT '创建用户',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '最新更新用户',
    `update_time` datetime COMMENT '最新更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

  PRIMARY KEY (`id`)
) COMMENT='系统表-用户部门表';

-- default value
-- 根节点
insert into
xtb_department(`id`, `name`, `md5`, `description`, `pid`, `leaf`, `lock`, `level`, `dept_path`, `manage_rtx`, `create_rtx`, `status`, `order_id`)
VALUES
(1, '部门根节点', '63a9f0ea7bb98050796b649e85481845', '部门根节点', 0, True , False, 1, '根节点', 'admin', 'admin', False, 1),
(2, '基础研发部', 'f99199aa3e689f8d339b909734aabdcb', '基础研发部', 1, True , False, 2, '部门根节点>基础研发部', 'admin', 'admin', False, 2),
(3, '推广销售部', 'b9639531758dcdb8d0e7494d6ed9b5ac', '推广销售部', 1, True , False, 2, '部门根节点>推广销售部', 'admin', 'admin', False, 3),
(4, '人力资源部', '38d7f0998b7acaf8db182219c7fb202c', '人力资源部', 1, True , True, 2, '部门根节点>人力资源部', 'admin', 'admin', False, 4);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-系统报表
-- create table && index
DROP TABLES IF EXISTS `xtb_xtbb`;
CREATE TABLE `xtb_xtbb`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(35) NOT NULL COMMENT '报表名称',
    `table` varchar(35) NOT NULL COMMENT '数据库表名',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `remark` varchar(200) COMMENT '报表说明',
    `order_id` int default 0 COMMENT '排序编码',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_xtbb_md5_index`(`md5`) USING HASH COMMENT 'md5唯一索引'
) COMMENT='系统表-系统报表';

delete from xtb_xtbb;


-- 系统表-系统报表字段
-- create table && index
DROP TABLES IF EXISTS `xtb_xtbb_field`;
CREATE TABLE `xtb_xtbb_field`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `field` varchar(35) NOT NULL COMMENT '数据库字段名称',
    `name_zh` varchar(35) NOT NULL COMMENT '字段英文名称',
    `name_ch` varchar(35) NOT NULL COMMENT '字段中文名称',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `xtbb` varchar(35) NOT NULL COMMENT '系统报表名称，关联xtb_xtbb表',
    `remark` varchar(100) COMMENT '字段说明',
    `mode` bool default False COMMENT '字段宽度模式：1最小宽度；0固定宽度，默认固定宽度',
    `width` decimal(10, 2) NOT NULL COMMENT '宽度',
    `align` varchar(35) NOT NULL COMMENT '对齐：left right center',
    `fixed` varchar(35) NOT NULL COMMENT '锁定：left right',
    `list` bool default True COMMENT '列表：1支持；0不支持',
    `list_type` varchar(35) NOT NULL COMMENT 'List字段类型',
    `export` bool default True COMMENT '导出：1支持；0不支持',
    `export_type` varchar(35) NOT NULL COMMENT 'Export字段类型',
    `null` bool default True COMMENT '空值：1允许；0不允许（主要涉及系统数据展示、数据导出）',
    `id_auto` bool default False COMMENT 'ID自增：1自增；0非自增，只对ID字段生效，默认非自增',
    `sortable` bool default False COMMENT '排序字段：1支持；0不支持，默认不支持排序',
    `extend` bool default False COMMENT '扩展字段：1扩展字段；0非扩展字段，拓展字段只对表头字段有效，默认非扩展字段',
    `filter` text COMMENT '字段筛选字段内容，主要是select、radio、checkbox',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `xtb_xtbb_field_md5_index`(`md5`) USING HASH COMMENT 'md5索引'
) COMMENT='系统表-系统报表字段';

-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
DROP TABLES IF EXISTS `xtb_api`;
CREATE TABLE `xtb_api`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `blueprint` varchar(25) NOT NULL COMMENT 'API接口blueprint',
    `apiname` varchar(35) NOT NULL COMMENT 'API接口View方法名称',
    `endpoint` varchar(65) NOT NULL COMMENT 'API接口endpoint',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `path` varchar(65) NOT NULL COMMENT 'API接口path，与request表关联',
    `method` varchar(35) NOT NULL default 'GET' COMMENT 'API接口请求方式：GET/POST/PUT/PATCH/DELETE',
    `short` varchar(35) NULL COMMENT 'API接口简述',
    `long` varchar(255) NULL COMMENT 'API接口详细描述',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',
    `order_id` int COMMENT '排序编码',

    PRIMARY KEY (`id`),
    UNIQUE INDEX `index_id`(`id`) USING HASH COMMENT 'id索引'
) COMMENT='API接口说明表';
-- 提示词：检索deploy/view下所有.py文件，形成xtb_api表插入的SQL语句
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统用户头像表
DROP TABLES IF EXISTS `xtb_user_avatar`;

CREATE TABLE `xtb_user_avatar`  (
	`id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
	`name` varchar(35) NOT NULL COMMENT '文件名称',
	`md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
	`format` VARCHAR(16) DEFAULT 'PNG' COMMENT '格式：PNG/JPG/WebP',
	`width` INT DEFAULT 0 COMMENT '宽(px)',
	`height` INT DEFAULT 0 COMMENT '高(px)',
	`size` BIGINT DEFAULT 0 COMMENT '文件大小(字节)',
	`type` varchar(35) NULL COMMENT '类型：枚举值avatar-type',
	`summary` varchar(255) NULL COMMENT '简要',
	`tag` varchar(55) NULL COMMENT '标签，用英文,分割',
	`url` varchar(120) NOT NULL COMMENT '存储地址',
	`or_url` varchar(120) NOT NULL COMMENT '原始图片存储地址，用于图片裁剪覆盖图片信息保留',
	`count` int DEFAULT 0 COMMENT '设置次数',
	`favorite` int DEFAULT 0 COMMENT '收藏次数',
    `lock` bool default False COMMENT '锁定状态：1锁定；0非锁定',
	`create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
	`create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
	`update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
	`update_time` datetime COMMENT '更新时间',
	`delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
	`delete_time` datetime COMMENT '删除时间',
	`status` bool default False COMMENT '数据状态：1注销；0启用（默认）',

  PRIMARY KEY (`id`)
) COMMENT='系统用户头像表';

-- 系统用户头像收藏表
DROP TABLE IF EXISTS `xtb_user_avatar_favorite`;
CREATE TABLE `xtb_user_avatar_favorite` (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `rtx_id` varchar(35) NOT NULL COMMENT '收藏用户RTX-ID',
    `avatar_md5` varchar(64) NOT NULL COMMENT '头像MD5-ID',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '取消收藏用户RTX-ID',
    `delete_time` datetime COMMENT '取消收藏时间',
    `status` bool DEFAULT FALSE COMMENT '收藏状态：1取消收藏；0已收藏',

    PRIMARY KEY (`id`),
    UNIQUE KEY `uq_user_avatar_favorite` (`rtx_id`, `avatar_md5`),
    KEY `idx_user_avatar_favorite_md5` (`avatar_md5`)
) COMMENT='系统表-用户头像收藏表';

CREATE UNIQUE INDEX xtb_user_avatar_index ON xtb_user_avatar (`md5`);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 钉钉消息-信息表
DROP TABLES IF EXISTS `salary_dtalk_message`;

CREATE TABLE `salary_qywx_message`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `file_name` varchar(80) NOT NULL COMMENT '文件名称',
    `file_local_url` varchar(150) NULL COMMENT '文件存储本地路径',
    `file_store_url` varchar(150) NULL COMMENT '文件存储云对象存储位置',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `robot` varchar(55) NULL COMMENT 'dtalk选择机器人配置md5-id',
    `count` int NULL default 0 COMMENT '消息文件发送的累积次数',
    `number` int NULL default 0 COMMENT '消息发送的累积次数',
    `nsheet` int default 1 COMMENT 'sheet数',
    `sheet_names` text COMMENT 'Sheets名称列表，以json方式存储',
    `sheet_columns` text COMMENT 'Sheets列名的集合，以json方式存储',
    `headers` text COMMENT 'excel的header信息，以json方式存储',
    `set_sheet` varchar(35) COMMENT '当前设置的sheet选择索引，列表格式',
    `cur_sheet` varchar(4) COMMENT '当前设置的sheet索引',
    `set_column` text COMMENT '当前设置的sheet选择索引，表头列表设置，json字符串',
    `set_title` text COMMENT '每个sheet页码的消息标题',
    `success` text COMMENT '发送成功人员名单',
    `failure` text COMMENT '发送失败人员名单',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='钉钉消息-信息表';

CREATE UNIQUE INDEX salary_dtalk_message_index ON salary_dtalk_message (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 钉钉消息-机器人配置表
DROP TABLES IF EXISTS `salary_dtalk_robot`;

CREATE TABLE `salary_dtalk_robot`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(30) NOT NULL COMMENT '机器人名称',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `key` varchar(30) NOT NULL COMMENT '机器人APP-KEY',
    `secret` varchar(80) NOT NULL COMMENT '机器人APP-SECRET',
    `agent_id` varchar(30) NOT NULL COMMENT '企业应用ID（AgentId）',
    `select` bool DEFAULT False COMMENT '是否当前为选择',
    `description` varchar(120) COMMENT '描述',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='钉钉消息-机器人配置表';

CREATE UNIQUE INDEX salary_dtalk_robot_index ON salary_dtalk_robot (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 钉钉消息-消息模板配置表
DROP TABLE IF EXISTS `salary_dtalk_template`;

CREATE TABLE `salary_dtalk_template`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `title_level` varchar(35) NOT NULL DEFAULT '###' COMMENT '标题级别，来自salary-title-level枚举value',
    `detail_dot` bool DEFAULT TRUE COMMENT '明细内容前是否带圆点标识',
    `ending` varchar(255) DEFAULT '' COMMENT '结束语，最多255字符',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool DEFAULT FALSE COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='钉钉消息-消息模板配置表';

CREATE UNIQUE INDEX salary_dtalk_template_index ON salary_dtalk_template (`md5`);
-- 旧库若存在非法标题级别，可执行：UPDATE `salary_dtalk_template` SET `title_level` = '###' WHERE `title_level` = '###3';
-- ----------------------------------------------------------------------------------------------
-- 企业微信消息-信息表
DROP TABLES IF EXISTS `salary_qywx_message`;

CREATE TABLE `salary_qywx_message`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `file_name` varchar(80) NOT NULL COMMENT '文件名称',
    `file_local_url` varchar(150) NULL COMMENT '文件存储本地路径',
    `file_store_url` varchar(150) NULL COMMENT '文件存储云对象存储位置',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `robot` varchar(55) NULL COMMENT 'qywx选择机器人配置md5-id',
    `count` int NULL default 0 COMMENT '消息文件发送的累积次数',
    `number` int NULL default 0 COMMENT '消息发送的累积条数',
    `nsheet` int default 1 COMMENT 'sheet数',
    `sheet_names` text COMMENT 'Sheets名称列表，以json方式存储',
    `sheet_columns` text COMMENT 'Sheets列名的集合，以json方式存储',
    `headers` text COMMENT 'excel的header信息，以json方式存储',
    `set_sheet` varchar(35) COMMENT '当前设置的sheet选择索引，列表格式',
    `cur_sheet` varchar(4) COMMENT '当前设置的sheet索引',
    `set_column` text COMMENT '当前设置的sheet选择索引，表头列表设置，json字符串',
    `set_title` text COMMENT '每个sheet页码的消息标题',
    `success` text COMMENT '发送成功人员名单',
    `failure` text COMMENT '发送失败人员名单',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='企业微信消息-信息表';

CREATE UNIQUE INDEX salary_qywx_message_index ON salary_qywx_message (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 企业微信消息-机器人配置表
DROP TABLES IF EXISTS `salary_qywx_robot`;

CREATE TABLE `salary_qywx_robot`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(30) NOT NULL COMMENT '机器人名称',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `key` varchar(30) NOT NULL COMMENT '企业ID（CorpID）',
    `secret` varchar(80) NOT NULL COMMENT '应用凭证密钥（Secret）',
    `agent_id` varchar(30) NOT NULL COMMENT '企业应用ID（AgentId）',
    `select` bool DEFAULT False COMMENT '是否当前为选择',
    `description` varchar(120) COMMENT '描述',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='企业微信消息-机器人配置表';

CREATE UNIQUE INDEX salary_qywx_robot_index ON salary_qywx_robot (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 企业微信消息-消息模板配置表
DROP TABLE IF EXISTS `salary_qywx_template`;

CREATE TABLE `salary_qywx_template`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `title_level` varchar(35) NOT NULL DEFAULT '###' COMMENT '标题级别，来自salary-title-level枚举value',
    `detail_dot` bool DEFAULT TRUE COMMENT '明细内容前是否带圆点标识',
    `ending` varchar(255) DEFAULT '' COMMENT '结束语，最多255字符',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID，模板按用户隔离',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool DEFAULT FALSE COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='企业微信消息-消息模板配置表';

CREATE UNIQUE INDEX salary_qywx_template_index ON salary_qywx_template (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 邮件消息-信息表
DROP TABLES IF EXISTS `salary_email_message`;

CREATE TABLE `salary_email_message`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `file_name` varchar(80) NOT NULL COMMENT '文件名称',
    `file_local_url` varchar(150) NULL COMMENT '文件存储本地路径',
    `file_store_url` varchar(150) NULL COMMENT '文件存储云对象存储位置',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `robot` varchar(55) NULL COMMENT '邮件服务配置md5-id',
    `count` int NULL default 0 COMMENT '消息文件发送的累积次数',
    `number` int NULL default 0 COMMENT '消息发送的累积条数',
    `nsheet` int default 1 COMMENT 'sheet数',
    `sheet_names` text COMMENT 'Sheets名称列表，以json方式存储',
    `sheet_columns` text COMMENT 'Sheets列名的集合，以json方式存储',
    `headers` text COMMENT 'excel的header信息，以json方式存储',
    `set_sheet` varchar(35) COMMENT '当前设置的sheet选择索引，列表格式',
    `cur_sheet` varchar(4) COMMENT '当前设置的sheet索引',
    `set_column` text COMMENT '当前设置的sheet选择索引，表头列表设置，json字符串',
    `set_title` text COMMENT '每个sheet页码的消息标题',
    `success` text COMMENT '发送成功人员邮箱名单',
    `failure` text COMMENT '发送失败人员邮箱名单',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='邮件消息-信息表';

CREATE UNIQUE INDEX salary_email_message_index ON salary_email_message (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 邮件消息-服务配置表
DROP TABLES IF EXISTS `salary_email_robot`;

CREATE TABLE `salary_email_robot`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(30) NOT NULL COMMENT '邮件服务名称',
    `md5` varchar(64) not null unique COMMENT '数据唯一标识：MD5-ID',
    `key` varchar(120) NOT NULL COMMENT 'SMTP服务器地址:端口',
    `secret` varchar(120) NOT NULL COMMENT '邮箱密码或授权码',
    `agent_id` varchar(120) NOT NULL COMMENT '发件邮箱地址',
    `select` bool DEFAULT False COMMENT '是否当前为选择',
    `description` varchar(120) COMMENT '描述',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='邮件消息-服务配置表';

CREATE UNIQUE INDEX salary_email_robot_index ON salary_email_robot (`md5`);
-- ----------------------------------------------------------------------------------------------
-- 邮件消息-消息模板配置表
DROP TABLE IF EXISTS `salary_email_template`;

CREATE TABLE `salary_email_template`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `title_level` varchar(35) NOT NULL DEFAULT '###' COMMENT '标题级别，来自salary-title-level枚举value',
    `table_direction` varchar(35) NOT NULL DEFAULT 'ROW' COMMENT '表格方向，来自salary-table-direction枚举value',
    `cell_width` int NOT NULL DEFAULT 120 COMMENT '单元格宽度，单位px',
    `cell_height` int NOT NULL DEFAULT 32 COMMENT '单元格高度，单位px',
    `label_bold` bool NOT NULL DEFAULT FALSE COMMENT '工资项名是否加粗：1是；0否',
    `content_font_size` int NOT NULL DEFAULT 12 COMMENT '表格内容字体大小，单位px',
    `ending_font_size` int NOT NULL DEFAULT 12 COMMENT '结束语字体大小，单位px',
    `ending` varchar(255) DEFAULT '' COMMENT '结束语，最多255字符',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID，模板按用户隔离',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool DEFAULT FALSE COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='邮件消息-消息模板配置表';
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- 系统表-Redis连接配置
DROP TABLE IF EXISTS `xtb_redis_config`;
CREATE TABLE `xtb_redis_config`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(55) NOT NULL COMMENT '配置名称',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `host` varchar(120) NOT NULL DEFAULT '127.0.0.1' COMMENT 'Redis主机地址',
    `port` int DEFAULT 6379 COMMENT 'Redis端口',
    `db` int DEFAULT 0 COMMENT 'Redis数据库编号',
    `password` varchar(120) DEFAULT NULL COMMENT 'Redis密码，为空表示无密码',
    `summary` varchar(255) DEFAULT NULL COMMENT '配置说明',
    `lock` bool DEFAULT FALSE COMMENT '锁定状态：1停用；0启用',
    `order_id` int DEFAULT 1 COMMENT '排序编码',
    `create_rtx` varchar(35) DEFAULT NULL COMMENT '创建用户RTX-ID',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) DEFAULT NULL COMMENT '更新用户RTX-ID',
    `update_time` datetime DEFAULT NULL COMMENT '更新时间',
    `delete_rtx` varchar(35) DEFAULT NULL COMMENT '删除用户RTX-ID',
    `delete_time` datetime DEFAULT NULL COMMENT '删除时间',
    `status` bool DEFAULT FALSE COMMENT '数据状态：1删除；0正常（默认）',
    PRIMARY KEY (`id`),
    UNIQUE KEY `xtb_redis_config_name_index` (`name`)
) COMMENT='系统表-Redis连接配置表';

-- 系统表-Redis缓存清理规则
DROP TABLE IF EXISTS `xtb_redis_rule`;
CREATE TABLE `xtb_redis_rule`  (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(55) NOT NULL COMMENT '规则名称',
    `md5` varchar(64) NOT NULL UNIQUE COMMENT '数据唯一标识：MD5-ID',
    `redis_md5` varchar(64) NOT NULL COMMENT '关联Redis连接配置MD5',
    `match` varchar(20) DEFAULT 'prefix' COMMENT '匹配方式（从枚举值获取）：prefix/pattern/regex',
    `pattern` varchar(255) NOT NULL COMMENT '键匹配内容，由后端解析执行',
    `max_keys` int DEFAULT 1000 COMMENT '单次清理最大键数量限制',
    `summary` varchar(255) DEFAULT NULL COMMENT '规则说明',
    `lock` bool DEFAULT FALSE COMMENT '锁定状态：1停用；0启用',
    `order_id` int DEFAULT 1 COMMENT '排序编码',
    `last_clean_time` datetime DEFAULT NULL COMMENT '上次清理时间',
    `last_clean_count` int DEFAULT 0 COMMENT '上次清理键数量',
    `create_rtx` varchar(35) DEFAULT NULL COMMENT '创建用户RTX-ID',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) DEFAULT NULL COMMENT '更新用户RTX-ID',
    `update_time` datetime DEFAULT NULL COMMENT '更新时间',
    `delete_rtx` varchar(35) DEFAULT NULL COMMENT '删除用户RTX-ID',
    `delete_time` datetime DEFAULT NULL COMMENT '删除时间',
    `status` bool DEFAULT FALSE COMMENT '数据状态：1删除；0正常（默认）',
    PRIMARY KEY (`id`),
    KEY `xtb_redis_rule_config_index` (`redis_md5`)
) COMMENT='系统表-Redis缓存清理规则表';
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- PDF文件记录表
-- create table
DROP TABLES IF EXISTS `tool_office_pdf`;

CREATE TABLE `tool_office_pdf` (
    `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增ID',
    `name` varchar(100) NOT NULL COMMENT '文件名称',
    `store_name` varchar(100) COMMENT '文件存储名称',
    `transfer_name` varchar(100) COMMENT '文件转换store存储名称',
    `md5` varchar(64) NOT NULL COMMENT '唯一标识：MD5-ID',
    `transfer` varchar(20) DEFAULT 'pending' COMMENT '转换任务状态：configuring/pending/processing/succeeded/failed',
    `transfer_time` datetime COMMENT '转换时间',
    `file_local_url` varchar(150) NULL COMMENT '文件存储本地路径',
    `file_store_url` varchar(150) NULL COMMENT '原始文件store对象存储资源路径（相对路径）',
    `file_transfer_url` varchar(150) NULL COMMENT '转换文件store对象存储资源路径（相对路径）',
    `mode` bool DEFAULT True COMMENT '转换模式：True页码，False指定页码',
    `start` int COMMENT '转换开始页',
    `end` int COMMENT '转换结束页',
    `pages` varchar(120) COMMENT '指定的转换页码，用英文,分割',
    `progress` int DEFAULT 0 COMMENT '转换进度百分比',
    `error_code` varchar(50) COMMENT '转换失败错误码',
    `error_message` varchar(255) COMMENT '转换失败原因',
    `error_detail` text COMMENT '转换失败结构化详情JSON',
    `page_count` int COMMENT 'PDF页数',
    `file_size` bigint COMMENT 'PDF文件大小（字节）',
    `source_md5` varchar(64) COMMENT 'PDF文件内容MD5',
    `create_rtx` varchar(35) COMMENT '创建用户RTX-ID',
    `create_time` datetime default CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_rtx` varchar(35) COMMENT '更新用户RTX-ID',
    `update_time` datetime COMMENT '更新时间',
    `delete_rtx` varchar(35) COMMENT '删除用户RTX-ID',
    `delete_time` datetime COMMENT '删除时间',
    `status` bool default False COMMENT '数据状态：1删除；0正常（默认）',

    PRIMARY KEY (`id`)
) COMMENT='PDF文件记录表';

CREATE UNIQUE INDEX tool_office_pdf_index ON tool_office_pdf (`md5`);
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =


















-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =


-- = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
