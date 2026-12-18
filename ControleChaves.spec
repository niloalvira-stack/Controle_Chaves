# -*- mode: python ; coding: utf-8 -*-
"""
Arquivo de configuração PyInstaller — Controle de Chaves
IFRS Campus Alvorada
Versão: 2.1 — Com suporte a Matplotlib/Numpy
"""

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.ini', '.'),
        ('config.py', '.'),
        ('assets', 'assets'),
        ('utils', 'utils'),
        ('interface', 'interface'),
        ('controle', 'controle'),
        ('admin', 'admin'),
        ('relatorios', 'relatorios'),
        ('autenticacao', 'autenticacao'),
    ],
    hiddenimports=[
        # Banco de dados
        'psycopg2',
        'psycopg2.extensions',

        # Autenticação
        'autenticacao',
        'autenticacao.session',
        'autenticacao.session_manager',
        'autenticacao.helpers_autenticacao',

        # Utils
        'utils',
        'utils.utils_bd',
        'utils.utils',
        'utils.utils_log',
        'utils.utils_email',
        'utils.caminhos',
        'utils.ui_colors',
        'utils.validacao',
        'utils.email_service',
        'utils.config_app',
        'utils.button_style',

        # Módulos do sistema
        'controle.movimentacoes',
        'controle.email_envio',
        'admin.utilizadores_tab',
        'admin.admin',
        'admin.log_viewer_tab',
        'relatorios.relatorios_tab',
        'relatorios.relatorios_graficos',

        # Relatórios — ReportLab
        'reportlab',
        'reportlab.lib',
        'reportlab.lib.styles',
        'reportlab.lib.pagesizes',
        'reportlab.platypus',
        'reportlab.pdfbase',
        'reportlab.pdfbase.pdfmetrics',
        'reportlab.pdfbase.ttfonts',

        # Gráficos — Matplotlib
        'matplotlib',
        'matplotlib.backends',
        'matplotlib.backends.backend_qtagg',
        'matplotlib.figure',
        'matplotlib.pyplot',
        'matplotlib.cm',
        'matplotlib.colors',

        # Dados Numéricos
        'numpy',

        # E-mail
        'email',
        'email.mime.multipart',
        'email.mime.text',
        'smtplib',

        # Validação e segurança
        'email_validator',
        'bcrypt',

        # Outros
        'datetime',
        'pathlib',
        'csv',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'pyzbar',
        'qrcode',
        'cv2',
        'tkinter',
        'pandas',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ControleChaves',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/icon.ico'
)