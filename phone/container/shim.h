/* SPDX-License-Identifier: GPL-2.0 */
/*
 * Names binder uses that the kernel doesn't export to modules. Each becomes a
 * wrapper in deps.c, which finds the real one when the module loads.
 */
#define __wake_up_pollfree shim___wake_up_pollfree
#define can_nice shim_can_nice
#define file_close_fd shim_file_close_fd
#define put_ipc_ns shim_put_ipc_ns
#define security_binder_set_context_mgr shim_security_binder_set_context_mgr
#define security_binder_transaction shim_security_binder_transaction
#define security_binder_transfer_binder shim_security_binder_transfer_binder
#define security_binder_transfer_file shim_security_binder_transfer_file
#define task_work_add shim_task_work_add
#define zap_page_range_single shim_zap_page_range_single
#define init_ipc_ns (*shim_init_ipc_ns)
