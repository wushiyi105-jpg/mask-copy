"""产品配置：文案、字段、样例和主题只在这里改。"""

PRODUCT = {
  "name": "Mask Copy",
  "scope": "local",
  "slug": "mask-copy",
  "pkg": "mask_copy",
  "cn": "遮挡副本",
  "kicker": "可复核的脱敏副本",
  "headline": "发出去之前，先在页面上看见每一块遮挡。",
  "deck": "上传有文字层的 PDF，按 PDF 点框选姓名、账号和金额；预览确认后重建图像层副本，并复核被遮文字无法再被提取。",
  "action": "上传并预览遮挡",
  "steps": [
    "上传有文字层的 PDF",
    "在页图上核对框位和覆盖",
    "确认导出并复核文本层为空"
  ],
  "fields": [
    {
      "name": "pdf",
      "label": "待脱敏 PDF",
      "type": "file",
      "accept": "application/pdf,.pdf",
      "hint": "文本层 PDF；最大 20 MB，最多 30 页"
    },
    {
      "name": "boxes",
      "label": "遮挡框（page,label,x,y,w,h,ok；坐标单位 PDF 点，左上角原点）",
      "type": "textarea",
      "rows": 10,
      "hint": "ok=yes 才会计入导出；有 no 时拒绝导出"
    }
  ],
  "sample": {
    "pages": "page,w,h,status\n1,595,842,checked\n2,595,842,checked",
    "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,150,260,24,yes\n1,证件号,60,210,320,24,yes\n2,联系人,60,130,220,24,yes\n2,账号,60,250,320,24,yes"
  },
  "theme": {
    "bg": "#ececec",
    "surface": "#ffffff",
    "ink": "#242424",
    "muted": "#6e6e6e",
    "line": "#d2d2d2",
    "accent": "#bf5a1c",
    "accent2": "#3d5f7a",
    "radius": "2px",
    "font": "system-ui, sans-serif",
    "serif": "Georgia, serif"
  },
  "layout": "split"
}
