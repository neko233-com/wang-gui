"""Windows-only host primitives for the Wang GUI supervisor.

No administrators, process discovery, external ACL command, or reused PID.
Create security descriptors before directories exist; verify exact owner DACL.
Create child suspended, assign to private unnamed job, then resume.
"""
from __future__ import annotations

import ctypes as C
from ctypes import wintypes as W
import os
from pathlib import Path
import stat
import subprocess
import time

if os.name != "nt":
    raise ImportError("Windows host primitives require native Windows")

import _winapi
import msvcrt

K = C.WinDLL("kernel32", use_last_error=True)
A = C.WinDLL("advapi32", use_last_error=True)
P = C.c_void_p
SIZE_T = C.c_size_t
DWORD = W.DWORD
BOOL = W.BOOL
HANDLE = W.HANDLE
FILE_ALL_ACCESS = 0x001F01FF
SE_DACL_PROTECTED = 0x1000
INHERITED_ACE = 0x10
OBJECT_INHERIT_ACE = 1
CONTAINER_INHERIT_ACE = 2
REPARSE_POINT = 0x400


def bind(dll, name, restype, *argtypes):
    function = getattr(dll, name)
    function.restype = restype
    function.argtypes = argtypes
    return function


GetCurrentProcess = bind(K, "GetCurrentProcess", HANDLE)
CloseHandle = bind(K, "CloseHandle", BOOL, HANDLE)
LocalFree = bind(K, "LocalFree", P, P)
OpenProcessToken = bind(A, "OpenProcessToken", BOOL, HANDLE, DWORD, C.POINTER(HANDLE))
GetTokenInformation = bind(A, "GetTokenInformation", BOOL, HANDLE, C.c_int, P, DWORD, C.POINTER(DWORD))
ConvertSidToStringSid = bind(A, "ConvertSidToStringSidW", BOOL, P, C.POINTER(P))
IsValidSid = bind(A, "IsValidSid", BOOL, P)
ConvertDescriptor = bind(A, "ConvertStringSecurityDescriptorToSecurityDescriptorW", BOOL, W.LPCWSTR, DWORD, C.POINTER(P), C.POINTER(DWORD))
GetNamedSecurityInfo = bind(A, "GetNamedSecurityInfoW", DWORD, W.LPWSTR, C.c_int, DWORD, C.POINTER(P), C.POINTER(P), C.POINTER(P), C.POINTER(P), C.POINTER(P))
GetDescriptorControl = bind(A, "GetSecurityDescriptorControl", BOOL, P, C.POINTER(W.WORD), C.POINTER(DWORD))
GetAclInformation = bind(A, "GetAclInformation", BOOL, P, P, DWORD, C.c_int)
GetAce = bind(A, "GetAce", BOOL, P, DWORD, C.POINTER(P))
GetDriveType = bind(K, "GetDriveTypeW", W.UINT, W.LPCWSTR)
GetVolumeInformation = bind(K, "GetVolumeInformationW", BOOL, W.LPCWSTR, W.LPWSTR, DWORD, C.POINTER(DWORD), C.POINTER(DWORD), C.POINTER(DWORD), W.LPWSTR, DWORD)


class SecurityAttributes(C.Structure):
    _fields_ = [("nLength", DWORD), ("lpSecurityDescriptor", P), ("bInheritHandle", BOOL)]


CreateDirectory = bind(K, "CreateDirectoryW", BOOL, W.LPCWSTR, C.POINTER(SecurityAttributes))


class AclSize(C.Structure):
    _fields_ = [("AceCount", DWORD), ("AclBytesInUse", DWORD), ("AclBytesFree", DWORD)]


class AceHeader(C.Structure):
    _fields_ = [("AceType", W.BYTE), ("AceFlags", W.BYTE), ("AceSize", W.WORD)]


def check(value):
    if not value:
        raise C.WinError(C.get_last_error())
    return value


def sid_text(pointer):
    if not pointer or not IsValidSid(pointer):
        raise OSError("invalid Windows SID")
    output = P()
    check(ConvertSidToStringSid(pointer, C.byref(output)))
    try:
        return C.wstring_at(output)
    finally:
        LocalFree(output)


def current_sid():
    token = HANDLE()
    check(OpenProcessToken(GetCurrentProcess(), 0x0008, C.byref(token)))  # TOKEN_QUERY
    try:
        size = DWORD()
        GetTokenInformation(token, 1, None, 0, C.byref(size))  # TokenUser
        if not size.value or size.value > 65536:
            raise OSError("invalid TokenUser buffer size")
        buffer = C.create_string_buffer(size.value)
        check(GetTokenInformation(token, 1, buffer, size, C.byref(size)))
        pointer = C.cast(buffer, C.POINTER(P))[0]  # TOKEN_USER.SidAndAttributes.Sid
        return sid_text(pointer)
    finally:
        CloseHandle(token)


def checked_local_path(path: Path, missing_leaf=False):
    path = Path(os.path.abspath(path))
    if path.drive.startswith("\\\\") or not path.anchor:
        raise OSError("private session requires local NTFS path")
    if GetDriveType(path.anchor) not in (2, 3):  # removable/fixed local
        raise OSError("private session requires local drive")
    flags = DWORD()
    fs = C.create_unicode_buffer(64)
    check(GetVolumeInformation(path.anchor, None, 0, None, None, C.byref(flags), fs, len(fs)))
    if fs.value.upper() != "NTFS" or not flags.value & 8:  # FILE_PERSISTENT_ACLS
        raise OSError("private session requires NTFS persistent ACLs")
    for item in [*reversed(path.parents), path]:
        if item == path and missing_leaf:
            continue
        st = item.lstat()
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & REPARSE_POINT:
            raise OSError("reparse point refused")
    return path


def extended(path):
    # Local absolute DOS-drive path only. No machine-wide long-path setting.
    return "\\\\?\\" + str(path)


def verify_private(path: Path, *, directory, protected=False):
    path = checked_local_path(path)
    st = path.lstat()
    if directory != stat.S_ISDIR(st.st_mode) or (not directory and not stat.S_ISREG(st.st_mode)):
        raise OSError("private file/directory type mismatch")
    owner = P()
    acl = P()
    descriptor = P()
    rc = GetNamedSecurityInfo(extended(path), 1, 1 | 4, C.byref(owner), None, C.byref(acl), None, C.byref(descriptor))
    if rc:
        raise C.WinError(rc)
    try:
        expected = current_sid()
        if not owner or sid_text(owner) != expected or not acl:
            raise OSError("private owner/DACL mismatch")
        control = W.WORD()
        revision = DWORD()
        check(GetDescriptorControl(descriptor, C.byref(control), C.byref(revision)))
        if protected and not control.value & SE_DACL_PROTECTED:
            raise OSError("private directory DACL not protected")
        info = AclSize()
        check(GetAclInformation(acl, C.byref(info), C.sizeof(info), 2))  # AclSizeInformation
        if info.AceCount != 1:
            raise OSError("private DACL must contain exactly one owner ACE")
        ace = P()
        check(GetAce(acl, 0, C.byref(ace)))
        header = AceHeader.from_address(ace.value)
        if header.AceType != 0 or header.AceSize < 20:  # ACCESS_ALLOWED_ACE
            raise OSError("private DACL requires owner allow ACE")
        expected_flags = (OBJECT_INHERIT_ACE | CONTAINER_INHERIT_ACE) if directory else 0
        if header.AceFlags not in (expected_flags, expected_flags | INHERITED_ACE):
            raise OSError("private DACL inheritance flags mismatch")
        if protected and header.AceFlags & INHERITED_ACE:
            raise OSError("protected directory ACE must be explicit")
        mask = DWORD.from_address(ace.value + 4).value
        if mask != FILE_ALL_ACCESS or sid_text(ace.value + 8) != expected:
            raise OSError("private DACL grants unexpected rights or trustee")
        return path
    finally:
        LocalFree(descriptor)


def create_private_directory(path: Path):
    path = checked_local_path(path, missing_leaf=True)
    sid = current_sid()
    descriptor = P()
    # Protected DACL only grants the current user full access, inheritable by
    # files and dirs. No account-name lookup, broad inherited access, or repair
    # of an existing directory. This is not a defense against an administrator
    # with explicit bypass privileges or another process running as that user.
    check(ConvertDescriptor(f"O:{sid}D:P(A;OICI;FA;;;{sid})", 1, C.byref(descriptor), None))
    try:
        attributes = SecurityAttributes(C.sizeof(SecurityAttributes), descriptor, False)
        check(CreateDirectory(extended(path), C.byref(attributes)))
    finally:
        LocalFree(descriptor)
    try:
        return verify_private(path, directory=True, protected=True)
    except BaseException:
        # Only the just-created empty directory is removed after proof failure.
        path.rmdir()
        raise


class BasicLimit(C.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", C.c_int64), ("PerJobUserTimeLimit", C.c_int64),
        ("LimitFlags", DWORD), ("MinimumWorkingSetSize", SIZE_T), ("MaximumWorkingSetSize", SIZE_T),
        ("ActiveProcessLimit", DWORD), ("Affinity", SIZE_T), ("PriorityClass", DWORD), ("SchedulingClass", DWORD),
    ]


class IoCounters(C.Structure):
    _fields_ = [(name, C.c_uint64) for name in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                                                "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class ExtendedLimit(C.Structure):
    _fields_ = [
        ("BasicLimitInformation", BasicLimit), ("IoInfo", IoCounters),
        ("ProcessMemoryLimit", SIZE_T), ("JobMemoryLimit", SIZE_T), ("PeakProcessMemoryUsed", SIZE_T), ("PeakJobMemoryUsed", SIZE_T),
    ]


class BasicAccounting(C.Structure):
    _fields_ = [(name, C.c_int64) for name in ("TotalUserTime", "TotalKernelTime", "ThisPeriodTotalUserTime", "ThisPeriodTotalKernelTime")] + [
        (name, DWORD) for name in ("TotalPageFaultCount", "TotalProcesses", "ActiveProcesses", "TotalTerminatedProcesses")
    ]


CreateJob = bind(K, "CreateJobObjectW", HANDLE, P, W.LPCWSTR)
SetJob = bind(K, "SetInformationJobObject", BOOL, HANDLE, C.c_int, P, DWORD)
AssignJob = bind(K, "AssignProcessToJobObject", BOOL, HANDLE, HANDLE)
QueryJob = bind(K, "QueryInformationJobObject", BOOL, HANDLE, C.c_int, P, DWORD, C.POINTER(DWORD))
TerminateJob = bind(K, "TerminateJobObject", BOOL, HANDLE, W.UINT)
ResumeThread = bind(K, "ResumeThread", DWORD, HANDLE)


class Child:
    """Direct native process handle and private Job Object, never PID lookup."""
    def __init__(self, argv, cwd, env=None):
        self.args = list(map(str, argv))
        self.returncode = None
        self.process = None
        self.job = None
        self.stdout = None
        hp = ht = reader = writer = None
        self.job = check(CreateJob(None, None))
        try:
            limits = ExtendedLimit()
            limits.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            check(SetJob(self.job, 9, C.byref(limits), C.sizeof(limits)))
            reader, writer = _winapi.CreatePipe(None, 0)
            os.set_handle_inheritable(reader, False)
            os.set_handle_inheritable(writer, True)
            with open(os.devnull, "rb") as null:
                stdin = msvcrt.get_osfhandle(null.fileno())
                os.set_handle_inheritable(stdin, True)
                start = subprocess.STARTUPINFO(dwFlags=_winapi.STARTF_USESTDHANDLES,
                    hStdInput=stdin,hStdOutput=writer,hStdError=writer,
                    lpAttributeList={"handle_list":[stdin,writer]})
                # CPython's _winapi bridge supports explicit handle-list
                # inheritance and returns the primary thread handle, unlike
                # Popen. The new thread cannot run before job assignment.
                hp,ht,self.pid,_ = _winapi.CreateProcess(self.args[0],subprocess.list2cmdline(self.args),
                    None,None,True,0x00000004 | 0x08000000,env,str(cwd),start)
            self.process = hp
            check(AssignJob(self.job, hp))
            if ResumeThread(ht) != 1:
                raise OSError("primary thread did not resume from exact suspended state")
            _winapi.CloseHandle(ht)
            ht = None
            _winapi.CloseHandle(writer)
            writer = None
            fd = msvcrt.open_osfhandle(reader, os.O_RDONLY | os.O_BINARY)
            reader = None
            self.stdout = os.fdopen(fd, "rb", buffering=0)
        except BaseException:
            try:
                if hp is not None:
                    try:
                        _winapi.TerminateProcess(hp, 1)
                        _winapi.WaitForSingleObject(hp, 5000)
                    finally:
                        _winapi.CloseHandle(hp)
                        self.process = None
            finally:
                if self.job:
                    CloseHandle(self.job)
                    self.job = None
            raise
        finally:
            for handle in (ht, reader, writer):
                if handle is not None:
                    _winapi.CloseHandle(handle)

    def poll(self):
        if self.returncode is None and self.process is not None:
            result = _winapi.WaitForSingleObject(self.process, 0)
            if result == _winapi.WAIT_OBJECT_0:
                self.returncode = _winapi.GetExitCodeProcess(self.process)
            elif result != _winapi.WAIT_TIMEOUT:
                raise OSError("process wait failed")
        return self.returncode

    def wait(self, timeout=None):
        if self.poll() is not None:
            return self.returncode
        milliseconds = _winapi.INFINITE if timeout is None else max(0,min(0xFFFFFFFE,int(timeout*1000+0.999)))
        result = _winapi.WaitForSingleObject(self.process, milliseconds)
        if result == _winapi.WAIT_TIMEOUT:
            raise subprocess.TimeoutExpired(self.args, timeout)
        if result != _winapi.WAIT_OBJECT_0:
            raise OSError("process wait failed")
        self.returncode = _winapi.GetExitCodeProcess(self.process)
        return self.returncode

    def active_count(self):
        if not self.job:
            return 0
        info = BasicAccounting()
        check(QueryJob(self.job, 1, C.byref(info), C.sizeof(info), None))
        return info.ActiveProcesses

    def terminate(self):
        if self.job and self.active_count():
            check(TerminateJob(self.job, 1))

    kill = terminate

    def close(self):
        # Even a normally exiting direct child could leave descendants.
        # Terminate only members of our unnamed private job, wait for the
        # actual accounting count, close handles (kill-on-close is fallback).
        error = None
        try:
            self.terminate()
            deadline = time.monotonic()+5
            while self.active_count():
                if time.monotonic() >= deadline:
                    raise OSError("owned job cleanup timed out")
                time.sleep(.02)
            if self.process is not None:
                self.wait(timeout=1)
        except BaseException as exc:
            error = exc
        finally:
            if self.process is not None:
                _winapi.CloseHandle(self.process)
                self.process = None
            if self.job:
                CloseHandle(self.job)
                self.job = None
        if error:
            raise error
