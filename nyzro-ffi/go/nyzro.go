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

type VideoInfo struct {
	Width           uint32
	Height          uint32
	FrameCount      uint32
	FPSNum          uint32
	FPSDen          uint32
	Flags           uint32
	AudioSampleRate uint32
	AudioChannels   uint32
}

func (i VideoInfo) HasAlpha() bool   { return (i.Flags & 1) != 0 }
func (i VideoInfo) HasAudio() bool   { return (i.Flags & 2) != 0 }
func (i VideoInfo) IsLossless() bool { return (i.Flags & 4) != 0 }

type VideoDecoder struct {
	h    *C.NyzroVideoHandle
	Info VideoInfo
}

func OpenVideo(data []byte, useGPU bool) (*VideoDecoder, error) {
	if len(data) == 0 {
		return nil, errors.New("empty NyzVid buffer")
	}
	gpuFlag := C.uint32_t(0)
	if useGPU {
		gpuFlag = 1
	}
	var h *C.NyzroVideoHandle
	rc := C.nyzro_vid_open((*C.uint8_t)(unsafe.Pointer(&data[0])), C.size_t(len(data)), gpuFlag, &h)
	if rc != C.NYZRO_OK || h == nil {
		return nil, errors.New(LastError())
	}
	var w, ht, fc, fn, fd, fl, sr, ch C.uint32_t
	if irc := C.nyzro_vid_get_info(h, &w, &ht, &fc, &fn, &fd, &fl); irc != C.NYZRO_OK {
		C.nyzro_vid_close(h)
		return nil, errors.New(LastError())
	}
	if arc := C.nyzro_vid_get_audio_info(h, &sr, &ch); arc != C.NYZRO_OK {
		C.nyzro_vid_close(h)
		return nil, errors.New(LastError())
	}
	return &VideoDecoder{
		h: h,
		Info: VideoInfo{
			Width:           uint32(w),
			Height:          uint32(ht),
			FrameCount:      uint32(fc),
			FPSNum:          uint32(fn),
			FPSDen:          uint32(fd),
			Flags:           uint32(fl),
			AudioSampleRate: uint32(sr),
			AudioChannels:   uint32(ch),
		},
	}, nil
}

func (d *VideoDecoder) Close() {
	if d.h != nil {
		C.nyzro_vid_close(d.h)
		d.h = nil
	}
}

func (d *VideoDecoder) Seek(targetFrame uint32) error {
	if rc := C.nyzro_vid_seek(d.h, C.uint32_t(targetFrame)); rc != C.NYZRO_OK {
		return errors.New(LastError())
	}
	return nil
}

func (d *VideoDecoder) DecodeNextWithAudio() (frameIndex uint32, usedGPU bool, rgba []byte, pcm []int16, ok bool, err error) {
	need := int(d.Info.Width) * int(d.Info.Height) * 4
	rgba = make([]byte, need)
	var fidx, gpu C.uint32_t
	var pcmPtr *C.int16_t
	var pcmLen C.size_t
	var dst *C.uint8_t
	if need > 0 {
		dst = (*C.uint8_t)(unsafe.Pointer(&rgba[0]))
	}
	rc := C.nyzro_vid_decode_next_rgba_audio(d.h, dst, C.size_t(need), &fidx, &gpu, &pcmPtr, &pcmLen)
	if rc == 1 {
		return 0, false, nil, nil, false, nil
	}
	if rc != C.NYZRO_OK {
		return 0, false, nil, nil, false, errors.New(LastError())
	}
	if pcmPtr != nil && pcmLen > 0 {
		n := int(pcmLen)
		pcm = make([]int16, n)
		src := unsafe.Slice((*int16)(unsafe.Pointer(pcmPtr)), n)
		copy(pcm, src)
		C.nyzro_vid_free_pcm_i16(pcmPtr, pcmLen)
	}
	return uint32(fidx), gpu != 0, rgba, pcm, true, nil
}

type VideoEncoder struct {
	h *C.NyzroVideoEncoderHandle
}

func CreateVideoEncoder(width, height, fpsNum, fpsDen uint32, hasAlpha bool, audioSampleRate, audioChannels uint32, quality uint8, gopSize uint32) (*VideoEncoder, error) {
	alphaFlag := C.uint32_t(0)
	if hasAlpha {
		alphaFlag = 1
	}
	var h *C.NyzroVideoEncoderHandle
	rc := C.nyzro_vid_encode_open_ex(
		C.uint32_t(width), C.uint32_t(height), C.uint32_t(fpsNum), C.uint32_t(fpsDen),
		alphaFlag, C.uint32_t(audioSampleRate), C.uint32_t(audioChannels),
		C.uint8_t(quality), C.uint32_t(gopSize), &h,
	)
	if rc != C.NYZRO_OK || h == nil {
		return nil, errors.New(LastError())
	}
	return &VideoEncoder{h: h}, nil
}

func (e *VideoEncoder) PushFrame(rgba []byte, pcm []int16) error {
	var rgbaPtr *C.uint8_t
	if len(rgba) > 0 {
		rgbaPtr = (*C.uint8_t)(unsafe.Pointer(&rgba[0]))
	}
	var pcmPtr *C.int16_t
	if len(pcm) > 0 {
		pcmPtr = (*C.int16_t)(unsafe.Pointer(&pcm[0]))
	}
	rc := C.nyzro_vid_encode_push_rgba_audio(e.h, rgbaPtr, C.size_t(len(rgba)), pcmPtr, C.size_t(len(pcm)))
	if rc != C.NYZRO_OK {
		return errors.New(LastError())
	}
	return nil
}

func (e *VideoEncoder) Finish() ([]byte, error) {
	var outPtr *C.uint8_t
	var outLen C.size_t
	rc := C.nyzro_vid_encode_finish(e.h, &outPtr, &outLen)
	if rc != C.NYZRO_OK {
		return nil, errors.New(LastError())
	}
	if outPtr == nil || outLen == 0 {
		return nil, nil
	}
	out := C.GoBytes(unsafe.Pointer(outPtr), C.int(outLen))
	C.nyzro_vid_free_bytes(outPtr, outLen)
	return out, nil
}

func (e *VideoEncoder) Close() {
	if e.h != nil {
		C.nyzro_vid_encode_close(e.h)
		e.h = nil
	}
}
