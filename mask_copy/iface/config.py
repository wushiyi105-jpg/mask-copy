"""产品配置：文案、字段、样例和主题只在这里改。"""

from typing import Any

PRODUCT: dict[str, Any] = {
  "name": "Mask Copy",
  "scope": "local",
  "slug": "mask-copy",
  "pkg": "mask_copy",
  "cn": "遮挡副本",
  "kicker": "可复核的脱敏副本",
  "headline": "发出去之前，先在页面上看见每一块遮挡。",
  "deck": "上传有文字层的 PDF，直接在页面上拖框；预览确认后重建图像层副本，并复核被遮文字、隐藏文字和附件都无法再被提取。",
  "action": "上传并打开遮挡台",
  "steps": [
    "上传有文字层的 PDF",
    "在页面上直接画框并逐页确认",
    "确认导出并复核文本层和附件"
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
      "hint": "可留空，上传后在页面上直接画；ok=yes 才会计入导出"
    }
  ],
  "sample": {
    "pages": "page,w,h,status\n1,595,842,checked\n2,595,842,checked\n3,595,842,checked\n4,595,842,checked",
    "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,174,230,24,yes\n1,证件号,60,234,230,24,yes\n1,银行账号,60,274,390,24,yes\n1,空白备注,60,320,240,28,yes\n2,联系人,60,158,260,24,yes\n2,电话,60,278,300,24,yes\n3,旋转页内部编号,100,65,25,135,yes\n4,附件说明,60,158,430,24,yes"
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
