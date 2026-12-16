-- 清理测试数据集（与 seed_test_data.sql 配套）
-- 仅删除本数据集 ID 段 9001+ 与 API 开户账号 6/7；不触碰官方种子
-- 执行：cmd /c "mysql -uroot --default-character-set=utf8mb4 elderly_care < cleanup_test_data.sql"
USE elderly_care;
SET NAMES utf8mb4;
DELETE FROM weekly_menu_item      WHERE id BETWEEN 9001 AND 9099;
DELETE FROM weekly_menu           WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder_meal_adjustment WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder_dietary_note    WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder_medication_time WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder_medication      WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_staff_attendance WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_staff_leave_application WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_staff_schedule   WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_evaluation       WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_service_order    WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_service_item     WHERE id BETWEEN 9001 AND 9099;
DELETE FROM health_warning        WHERE id BETWEEN 9001 AND 9099;
DELETE FROM health_record         WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_staff            WHERE id BETWEEN 9001 AND 9099;
DELETE FROM emergency_contact     WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder_family          WHERE id BETWEEN 9001 AND 9099;
DELETE FROM elder                 WHERE id BETWEEN 9001 AND 9099;
DELETE FROM care_activity         WHERE id BETWEEN 9001 AND 9099;
DELETE FROM sys_operation_log     WHERE id BETWEEN 9001 AND 9099;
-- API 真实开户的两个账号（jsb@43149 / hlyb@79850）及其角色关联
DELETE FROM sys_user_role WHERE user_id IN (6,7);
DELETE FROM sys_user      WHERE id IN (6,7);
-- API 开户产生的测试账号（username 随机、real_name 固定）：按姓名清理保证可重复
DELETE FROM sys_user_role WHERE user_id IN (SELECT id FROM (SELECT id FROM sys_user WHERE real_name = '测试家属丁') t);
DELETE FROM sys_user      WHERE real_name = '测试家属丁';
-- 用例新建的老人/服务项目（自增 id 可能超出 9099 段）：按姓名/编码兜底清理
DELETE FROM elder             WHERE name LIKE '测试新增%';
DELETE FROM care_service_item WHERE service_code = 'TEST_CLEAN';
-- 说明：开户/登录产生的操作日志作为历史保留，不删除
SELECT 'cleanup done' AS msg;