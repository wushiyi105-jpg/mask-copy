"""产品配置：文案、字段、样例和主题只在这里改。"""

PRODUCT = {
  "name": "Mask Copy",
  "scope": "local",
  "slug": "mask-copy",
  "pkg": "mask_copy",
  "cn": "遮挡副本",
  "kicker": "可复核的脱敏副本",
  "headline": "发出去之前，先看哪一页还没遮完。",
  "deck": "按页登记待遮框和确认状态；覆盖率和未核对页分开显示，输出只保留处理后的图像层。",
  "action": "核对遮挡覆盖",
  "steps": [
    "导入页列表",
    "框选并确认遮挡",
    "导出前逐页核对"
  ],
  "fields": [
    {
      "name": "pages",
      "label": "页面（page,w,h,status）",
      "rows": 6
    },
    {
      "name": "boxes",
      "label": "遮挡框（page,label,x,y,w,h,ok）",
      "rows": 8
    }
  ],
  "sample": {
    "pages": "page,w,h,status\n1,595,842,checked\n2,595,842,unchecked\n3,842,595,checked\n4,595,842,unchecked",
    "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,80,180,30,yes\n1,账号,60,140,260,30,yes\n2,姓名,60,80,180,30,yes\n2,账号,60,140,260,30,no\n3,邮箱,80,90,240,30,no"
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
