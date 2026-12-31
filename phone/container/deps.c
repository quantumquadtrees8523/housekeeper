// SPDX-License-Identifier: GPL-2.0
/* The kernel functions binder needs but modules can't link to. See shim.h. */
#include <linux/fdtable.h>
#include <linux/file.h>
#include <linux/ipc_namespace.h>
#include <linux/kprobes.h>
#include <linux/mm.h>
#include <linux/module.h>
#include <linux/nsproxy.h>
#include <linux/sched.h>
#include <linux/sched/task.h>
#include <linux/security.h>
#include <linux/task_work.h>
#include <linux/wait.h>

struct ipc_namespace *shim_init_ipc_ns;

#define WRAP(ret, name, proto, args) \
	static ret (*p_##name) proto; \
	ret shim_##name proto { return p_##name args; }

WRAP(void, __wake_up_pollfree, (struct wait_queue_head *w), (w))
WRAP(int, can_nice, (const struct task_struct *p, const int n), (p, n))
WRAP(struct file *, file_close_fd, (unsigned int fd), (fd))
WRAP(void, put_ipc_ns, (struct ipc_namespace *ns), (ns))
WRAP(int, security_binder_set_context_mgr, (const struct cred *m), (m))
WRAP(int, security_binder_transaction,
     (const struct cred *f, const struct cred *t), (f, t))
WRAP(int, security_binder_transfer_binder,
     (const struct cred *f, const struct cred *t), (f, t))
WRAP(int, security_binder_transfer_file,
     (const struct cred *f, const struct cred *t, const struct file *file),
     (f, t, file))
WRAP(int, task_work_add,
     (struct task_struct *t, struct callback_head *w,
      enum task_work_notify_mode m), (t, w, m))
WRAP(void, zap_page_range_single,
     (struct vm_area_struct *v, unsigned long a, unsigned long s,
      struct zap_details *d), (v, a, s, d))

/* Strings, not macro arguments, so that shim.h doesn't rename them too. */
static const struct {
	const char *name;
	void **to;
} wanted[] = {
	{ "__wake_up_pollfree", (void **)&p___wake_up_pollfree },
	{ "can_nice", (void **)&p_can_nice },
	{ "file_close_fd", (void **)&p_file_close_fd },
	{ "put_ipc_ns", (void **)&p_put_ipc_ns },
	{ "security_binder_set_context_mgr",
	  (void **)&p_security_binder_set_context_mgr },
	{ "security_binder_transaction",
	  (void **)&p_security_binder_transaction },
	{ "security_binder_transfer_binder",
	  (void **)&p_security_binder_transfer_binder },
	{ "security_binder_transfer_file",
	  (void **)&p_security_binder_transfer_file },
	{ "task_work_add", (void **)&p_task_work_add },
	{ "zap_page_range_single", (void **)&p_zap_page_range_single },
};

int binder_deps_init(void);
int binder_deps_init(void)
{
	struct kprobe kp = { .symbol_name = "kallsyms_lookup_name" };
	unsigned long (*lookup)(const char *name);
	int i, ret = register_kprobe(&kp);

	if (ret)
		return ret;
	lookup = (void *)kp.addr;
	unregister_kprobe(&kp);

	for (i = 0; i < ARRAY_SIZE(wanted); i++) {
		*wanted[i].to = (void *)lookup(wanted[i].name);
		if (!*wanted[i].to) {
			pr_err("binder: this kernel has no %s\n", wanted[i].name);
			return -ENOENT;
		}
	}
	shim_init_ipc_ns = init_task.nsproxy->ipc_ns;
	return 0;
}
