# 过程协议验收证据索引

状态以实际运行的测试函数或运行包为准。“部分”表示证据仍缺。历史协议测试只覆盖其共享机制，不能单独证明新版路径。

| 条目 | 验证入口与当前边界 |
|---|---|
| T01–T04 | test_frozen_cards_background_and_old_intentions、test_actual_request_is_blind、test_blind_opening_and_paired_exchange。覆盖可重复的四门卡片、同一学生跨条件同序、Ollama/vLLM 完整请求和 schema。test_interview_wire_excludes_other_private_and_future_state 检查访谈实际构造的请求。 |
| T05–T07 | test_controlled_arms_start_at_same_opening、test_frozen_cards_background_and_old_intentions、test_same_handbook_edition_does_not_retrigger_appraisal。给定疑问及模型自述分开保存，查阅事件改变已读集合。 |
| T08–T11 | test_blind_opening_and_paired_exchange、test_multicast_is_one_message_three_independent_reads、test_group_delivery_independent_of_reading、test_frozen_cards_background_and_old_intentions。后两组传递机制另有旧协议覆盖。 |
| T12–T14 | test_partial_forward_and_duplicate_root、test_frozen_peer_intent_multiple_copies_and_independent_base、test_frozen_cards_background_and_old_intentions、test_q8_thresholds_and_firsthand_year。覆盖根来源、可见修课背景、保留学年。多次转述后的语义偏移仍需抽查。 |
| T15–T17 | test_no_encounters_outside_shared_hours、test_formal_size_paired_cli_replay_and_suppressed_encounters。test_non_course_encounter_records_words_without_course_evidence 验证非选课话题的原话、日志和零课程证据。 |
| T18–T23 | test_read_question_reply_and_exact_claim_chain 的两条和六条发言参数，test_blind_opening_and_paired_exchange，实际四人 8B 的收件窗口。两人回复链的最后一条标 turn_cap。正常拒绝或不回复与到达上限分别保存。 |
| T24–T27 | test_notice_wait_and_reported_rank、test_no_new_trigger_and_wait_clamping、test_resume_and_permissions、test_transport_failure_has_bounded_retry。peer_report 分列有机会、有效不发言、只有失败机会。当前程序对收件、回复分别计数；跨 Slurm 作业恢复尚缺真实中断演练。 |
| T28–T31 | test_double_claim_keeps_each_stance_and_an_unchanged_choice、test_read_question_reply_and_exact_claim_chain、test_controlled_arms_start_at_same_opening。证据引用和个人反思分别记录。 |
| T32–T37 | test_observer_score_sign_with_other_inputs_fixed、test_bundle_hash_and_recomputation、test_isolation_and_ineligible_commit、test_closing_including_failed_final_answers、test_semantic_review_distinguishes_permission_from_support。真实 14B 事件 20 是引文可访问但解释引用另一课程的反例。 |
| T38–T44 | test_formal_size_paired_cli_replay_and_suppressed_encounters、test_contact_schedule_nested_and_reproducible、test_controlled_arms_start_at_same_opening、test_bundle_hash_and_recomputation。20 人 14 天 mock 自然/隔离走正式 CLI、校验、重导出；四种指定暴露来自同一份基线。 |
| T45–T48 | Flow.test.tsx 的分子、分母及成员检查、tests/replay.cjs、tests/standalone.cjs。断网回放、原包导入、选人回退与配对表已实测。学生筛选、可展开消息–收件人成员列表已实现。未报告的历史字段显示缺失；旧包与新版统计完全隔离及全部筛选组合的专门验收仍缺。 |
| T49–T50 | 已审查 14B 作业 3242185 和 3244077 的配置、token、延迟、原始输出与资源。新版 CLI 帮助只包含过程实验与回放，部署白名单显式列出文件。旧研究资料的全量处置台账与 HPC 配额盘点尚缺。 |
