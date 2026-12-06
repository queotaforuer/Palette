# Build on Windows: python -m PyInstaller --clean --noconfirm PALETTE.spec
from PyInstaller.utils.hooks import collect_data_files

a = Analysis(['main.py'], datas=collect_data_files('customtkinter'))
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='PALETTE', console=False)
coll = COLLECT(exe, a.binaries, a.datas, name='PALETTE')
