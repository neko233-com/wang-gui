#!/usr/bin/env python3
"""Tiny owned-file capture path boundary; no user-data or arbitrary file read."""
import hashlib
import importlib.util
import os
from pathlib import Path
import struct
import sys
import tempfile
sys.dont_write_bytecode=True
TOOL=Path(__file__).resolve().parents[2]/'scripts/gui_dev.py'
spec=importlib.util.spec_from_file_location('capture_boundary',TOOL);gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)

def main():
    with tempfile.TemporaryDirectory(prefix='wang-capture-boundary-') as temp:
        root=Path(temp).resolve();assert gui.private_dir(root)==root
        header=bytearray(54);header[:2]=b'BM';struct.pack_into('<I',header,2,58);struct.pack_into('<I',header,10,54);struct.pack_into('<I',header,14,40);struct.pack_into('<iiHHII',header,18,1,1,1,32,0,4)
        data=bytes(header)+b'\x34\x56\x78\xff';good=root/'Good.bmp';good.write_bytes(data)
        stamp={'frame':1,'fingerprint':'a'*64};request={**stamp,'verified':True}
        def response(name):return {'ok':True,**stamp,'captureReceipt':{'schema':'wang-gui-capture/v1','name':name,'width':1,'height':1,'byteLength':58,**stamp}}
        def denied(name, phrase):
            try:gui.verify_capture_response({'run':root},request,response(name))
            except gui.Refused as exc:assert phrase in str(exc),str(exc)
            else:raise AssertionError('unexpected capture file acceptance')
        assert gui.verify_capture_response({'run':root},request,response('Good.bmp'))['captureReceipt']['sha256']==hashlib.sha256(data).hexdigest()
        os.link(good,root/'Hard.bmp');denied('Hard.bmp','one link');denied('Good.bmp','one link');(root/'Hard.bmp').unlink()
        (root/'Link.bmp').symlink_to(good);denied('Link.bmp','symlinks');(root/'Link.bmp').unlink()
        denied('NUL.bmp','device basename');denied('../Good.bmp','name refused')
        assert gui.verify_capture_response({'run':root},request,response('Good.bmp'))['captureVerified']
        print('capture-boundary-ok hardlink=refused symlink=refused device=refused traversal=refused regular=pass')
if __name__=='__main__':main()
