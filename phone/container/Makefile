obj-m := binder_linux.o
binder_linux-y := binder.o binder_alloc.o binderfs.o deps.o
ccflags-y += -I$(src) -include $(src)/shim.h
ccflags-y += -DCONFIG_ANDROID_BINDER_IPC=1 -DCONFIG_ANDROID_BINDERFS=1
ccflags-y += -DCONFIG_ANDROID_BINDER_DEVICES=\"binder,hwbinder,vndbinder\"
