package nyzro

/*
#cgo CFLAGS: -I../include
#cgo windows LDFLAGS: -L../lib/win-x64 -lnyzro_sdk
#cgo linux LDFLAGS: -L../bin/linux-x64 -lnyzro_sdk -Wl,-rpath,${SRCDIR}/../bin/linux-x64
#cgo darwin LDFLAGS: -L../bin/macos-arm64 -lnyzro_sdk -Wl,-rpath,${SRCDIR}/../bin/macos-arm64
#include "nyzro_sdk.h"
#include <stdlib.h>
*/
import "C"
import (
	"errors"
	"unsafe"
)

type ArchiveMount struct {
	h *C.NyzroArchiveHandle
}

func LastError() string {
	return C.GoString(C.nyzro_last_error())
}

func Version() string {
	return C.GoString(C.nyzro_sdk_version())
}

func SetLicenseKey(key string) error {
	var ckey *C.char
	if key != "" {
		ckey = C.CString(key)
		defer C.free(unsafe.Pointer(ckey))
	}
	if rc := C.nyzro_sdk_set_license_key(ckey); rc != C.NYZRO_OK {
		return errors.New(LastError())
	}
	return nil
}

func SetAppID(appID string) error {
	var capp *C.char
	if appID != "" {
		capp = C.CString(appID)
		defer C.free(unsafe.Pointer(capp))
	}
	if rc := C.nyzro_sdk_set_app_id(capp); rc != C.NYZRO_OK {
		return errors.New(LastError())
	}
	return nil
}

func MountArchive(path string, password string, cacheMb uint32) (*ArchiveMount, error) {
	cp := C.CString(path)
	defer C.free(unsafe.Pointer(cp))
	var cpw *C.char
	if password != "" {
		cpw = C.CString(password)
		defer C.free(unsafe.Pointer(cpw))
	}
	var handle *C.NyzroArchiveHandle
	rc := C.nyzro_mount_archive(cp, cpw, 0, C.uint32_t(cacheMb), &handle)
	if rc != C.NYZRO_OK || handle == nil {
		return nil, errors.New(LastError())
	}
	C.nyzro_vfs_set_budget_ex(handle, 2, 200, 0, 0)
	return &ArchiveMount{h: handle}, nil
}

func (m *ArchiveMount) Close() {
	if m.h != nil {
		C.nyzro_unmount_archive_ex(m.h, 2000)
		m.h = nil
	}
}

func (m *ArchiveMount) ListDirJSON(prefix string) (string, error) {
	var cp *C.char
	if prefix != "" {
		cp = C.CString(prefix)
		defer C.free(unsafe.Pointer(cp))
	}
	var outPtr *C.uint8_t
	var outLen C.size_t
	rc := C.nyzro_vfs_list_dir_json(m.h, cp, &outPtr, &outLen)
	if rc != C.NYZRO_OK {
		return "", errors.New(LastError())
	}
	defer C.nyzro_free_buffer(outPtr, outLen)
	return C.GoStringN((*C.char)(unsafe.Pointer(outPtr)), C.int(outLen)), nil
}

func (m *ArchiveMount) ReadRange(relPath string, offset uint64, length int) ([]byte, error) {
	cr := C.CString(relPath)
	defer C.free(unsafe.Pointer(cr))
	buf := make([]byte, length)
	var written C.size_t
	var dst *C.uint8_t
	if length > 0 {
		dst = (*C.uint8_t)(unsafe.Pointer(&buf[0]))
	}
	rc := C.nyzro_vfs_read_range(m.h, cr, C.uint64_t(offset), C.size_t(length), dst, C.size_t(len(buf)), &written)
	if rc != C.NYZRO_OK {
		return nil, errors.New(LastError())
	}
	return buf[:int(written)], nil
}

func UpdaterCheckJSON(optsJSON string) (string, error) {
	co := C.CString(optsJSON)
	defer C.free(unsafe.Pointer(co))
	var outPtr *C.uint8_t
	var outLen C.size_t
	rc := C.nyzro_updater_check_json(co, &outPtr, &outLen)
	if rc != C.NYZRO_OK {
		return "", errors.New(LastError())
	}
	defer C.nyzro_free_buffer(outPtr, outLen)
	return C.GoStringN((*C.char)(unsafe.Pointer(outPtr)), C.int(outLen)), nil
}

func UpdaterApplyJSON(optsJSON string) (string, error) {
	co := C.CString(optsJSON)
	defer C.free(unsafe.Pointer(co))
	var outPtr *C.uint8_t
	var outLen C.size_t
	rc := C.nyzro_updater_apply(co, nil, nil, nil, &outPtr, &outLen)
	if rc != C.NYZRO_OK {
		return "", errors.New(LastError())
	}
	defer C.nyzro_free_buffer(outPtr, outLen)
	return C.GoStringN((*C.char)(unsafe.Pointer(outPtr)), C.int(outLen)), nil
}
