// Tailwind 配置：从页面内联的 tailwind.config 原样搬出，供本地编译使用。
// 页面不再从 cdn.tailwindcss.com 拉运行时，构建时产出一份静态 CSS。
module.exports = {
  "darkMode": "class",
  "theme": {
    "extend": {
      "colors": {
        "mascot-ink": "#0B0F17",
        "mascot-beret": "#1668C4",
        "sky-glow": "#4CB5FF",
        "sun-gold": "#F5B82E",
        "success": "#12805C",
        "on-success": "#FFFFFF",
        "warning": "#B45309",
        "on-warning": "#FFFFFF",
        "info": "#00509D",
        "on-info": "#FFFFFF",
        "light-primary": "#00509D",
        "light-on-primary": "#FFFFFF",
        "light-primary-container": "#1668C4",
        "light-on-primary-container": "#E1E9FF",
        "light-secondary": "#4C6075",
        "light-on-secondary": "#FFFFFF",
        "light-secondary-container": "#CCE2FA",
        "light-on-secondary-container": "#1D3245",
        "light-tertiary": "#694B00",
        "light-on-tertiary": "#FFFFFF",
        "light-tertiary-container": "#886200",
        "light-on-tertiary-container": "#FFE6BC",
        "light-error": "#BA1A1A",
        "light-on-error": "#FFFFFF",
        "light-error-container": "#FFDAD6",
        "light-on-error-container": "#93000A",
        "light-background": "#F6FAFE",
        "light-on-background": "#171C1F",
        "light-surface": "#F6FAFE",
        "light-surface-dim": "#D6DADE",
        "light-surface-bright": "#FFFFFF",
        "light-surface-container-lowest": "#FFFFFF",
        "light-surface-container-low": "#F0F4F8",
        "light-surface-container": "#EAEEF2",
        "light-surface-container-high": "#E4E9ED",
        "light-surface-container-highest": "#DFE3E7",
        "light-on-surface": "#171C1F",
        "light-surface-variant": "#DEE2F0",
        "light-on-surface-variant": "#414752",
        "light-outline": "#727783",
        "light-outline-variant": "#C1C6D4",
        "light-inverse-surface": "#2C3134",
        "light-inverse-on-surface": "#EDF1F5",
        "light-inverse-primary": "#A9C7FF",
        "dark-primary": "#A9C7FF",
        "dark-on-primary": "#003063",
        "dark-primary-container": "#1668C4",
        "dark-on-primary-container": "#E1E9FF",
        "dark-secondary": "#B3C9E0",
        "dark-on-secondary": "#1D3245",
        "dark-secondary-container": "#374B5F",
        "dark-on-secondary-container": "#E8F2FF",
        "dark-tertiary": "#FABC33",
        "dark-on-tertiary": "#412D00",
        "dark-tertiary-container": "#886200",
        "dark-on-tertiary-container": "#FFE6BC",
        "dark-error": "#FFB4AB",
        "dark-on-error": "#690005",
        "dark-error-container": "#93000A",
        "dark-on-error-container": "#FFDAD6",
        "dark-background": "#0F1417",
        "dark-on-background": "#DFE3E7",
        "dark-surface": "#0F1417",
        "dark-surface-dim": "#0A0F12",
        "dark-surface-bright": "#353A3D",
        "dark-surface-container-lowest": "#0A0F12",
        "dark-surface-container-low": "#171C1F",
        "dark-surface-container": "#1B2023",
        "dark-surface-container-high": "#262B2E",
        "dark-surface-container-highest": "#313539",
        "dark-on-surface": "#DFE3E7",
        "dark-surface-variant": "#414752",
        "dark-on-surface-variant": "#C1C6D4",
        "dark-outline": "#8C919E",
        "dark-outline-variant": "#414752",
        "dark-inverse-surface": "#DFE3E7",
        "dark-inverse-on-surface": "#2C3134",
        "dark-inverse-primary": "#005DB6"
      },
      "borderRadius": {
        "sm": "8px",
        "DEFAULT": "12px",
        "md": "16px",
        "lg": "20px",
        "xl": "24px",
        "2xl": "32px",
        "full": "9999px"
      },
      "spacing": {
        "gutter-xs": "4px",
        "gutter-sm": "8px",
        "gutter-md": "16px",
        "gutter-lg": "24px",
        "gutter-xl": "32px",
        "section": "64px",
        "section-lg": "96px",
        "page-margin": "24px"
      },
      "fontFamily": {
        "display": [
          "\"Red Hat Text\"",
          "sans-serif"
        ],
        "headline": [
          "\"Red Hat Text\"",
          "sans-serif"
        ],
        "title": [
          "\"Instrument Sans\"",
          "sans-serif"
        ],
        "body": [
          "\"Instrument Sans\"",
          "sans-serif"
        ],
        "label": [
          "\"Instrument Sans\"",
          "sans-serif"
        ],
        "mono": [
          "\"Source Code Pro\"",
          "monospace"
        ]
      },
      "fontSize": {
        "display-lg": [
          "60px",
          {
            "lineHeight": "66px",
            "letterSpacing": "-1.5px",
            "fontWeight": "700"
          }
        ],
        "display-lg-mobile": [
          "32px",
          {
            "lineHeight": "38px",
            "letterSpacing": "-0.5px",
            "fontWeight": "700"
          }
        ],
        "display-md": [
          "44px",
          {
            "lineHeight": "50px",
            "letterSpacing": "-1px",
            "fontWeight": "700"
          }
        ],
        "display-md-mobile": [
          "28px",
          {
            "lineHeight": "34px",
            "letterSpacing": "-0.4px",
            "fontWeight": "700"
          }
        ],
        "headline-lg": [
          "36px",
          {
            "lineHeight": "44px",
            "letterSpacing": "-0.6px",
            "fontWeight": "700"
          }
        ],
        "headline-lg-mobile": [
          "24px",
          {
            "lineHeight": "30px",
            "letterSpacing": "-0.3px",
            "fontWeight": "700"
          }
        ],
        "headline-md": [
          "24px",
          {
            "lineHeight": "32px",
            "letterSpacing": "-0.3px",
            "fontWeight": "600"
          }
        ],
        "headline-sm": [
          "20px",
          {
            "lineHeight": "28px",
            "letterSpacing": "-0.2px",
            "fontWeight": "600"
          }
        ],
        "title-lg": [
          "18px",
          {
            "lineHeight": "26px",
            "letterSpacing": "0px",
            "fontWeight": "600"
          }
        ],
        "title-md": [
          "16px",
          {
            "lineHeight": "24px",
            "letterSpacing": "0px",
            "fontWeight": "600"
          }
        ],
        "body-lg": [
          "18px",
          {
            "lineHeight": "28px",
            "letterSpacing": "0px",
            "fontWeight": "400"
          }
        ],
        "body-md": [
          "15px",
          {
            "lineHeight": "24px",
            "letterSpacing": "0px",
            "fontWeight": "400"
          }
        ],
        "body-sm": [
          "13px",
          {
            "lineHeight": "20px",
            "letterSpacing": "0.1px",
            "fontWeight": "400"
          }
        ],
        "label-lg": [
          "15px",
          {
            "lineHeight": "20px",
            "letterSpacing": "0.1px",
            "fontWeight": "600"
          }
        ],
        "label-md": [
          "13px",
          {
            "lineHeight": "18px",
            "letterSpacing": "0.2px",
            "fontWeight": "600"
          }
        ],
        "label-sm": [
          "11px",
          {
            "lineHeight": "16px",
            "letterSpacing": "0.4px",
            "fontWeight": "600"
          }
        ],
        "mono-sm": [
          "13px",
          {
            "lineHeight": "20px",
            "letterSpacing": "0px",
            "fontWeight": "500"
          }
        ]
      },
      "transitionDuration": {
        "state-change": "120ms",
        "surface-enter": "280ms",
        "surface-exit": "180ms",
        "photo-sort": "420ms"
      },
      "transitionDelay": {
        "state-change": "0ms",
        "surface-enter": "0ms",
        "surface-exit": "0ms",
        "photo-sort": "0ms"
      },
      "transitionTimingFunction": {
        "state-change": "ease-out",
        "surface-enter": "cubic-bezier(0.2, 0, 0, 1)",
        "surface-exit": "cubic-bezier(0.3, 0, 1, 1)",
        "photo-sort": "cubic-bezier(0.22, 1, 0.36, 1)"
      }
    }
  }
};

// 中文页面由 gen_zh.py 从英文源生成，类名与英文页一致；
// 这里把两套源码都纳入扫描，避免中文页独有的类被裁掉。
//
// 内容页（content/ 下的 Markdown）编译成 HTML 的时机晚于 Tailwind 的
// 扫描，所以它们的类名也必须显式加进来，否则内容页上的所有 class
// 都不会出现在编译后的 CSS 里——页面会退回成无样式的裸 HTML。
// build_content.py 把类名集中在 tools/build_content.py 的 _classes()，
// 这里同步一份，两边改一处就要改两处。
module.exports.content = [
  'src/pages/*.html',
  'src/pages/*.zh.html',
  'build/content/**/*.html',
  'build.py',
  'tools/build_content.py',
];

// 跳转到正文链接（skip to content）由 build.py 在构建时注入，源码里
// 不存在，Tailwind 扫不到，所以显式保留它需要的类。
// 变体类名（focus:...）要写完整类名，pattern 匹配的是类名本身。
module.exports.safelist = [
  'sr-only',
  'not-sr-only',
  'mt-2',
  // the home page's guide cards, injected at build time
  'gap-2',
  'mt-3',
  'p-5',
  'mt-gutter-lg',
  'focus:absolute',
  'focus:top-3',
  'focus:left-3',
  'focus:z-50',
  'focus:rounded-md',
  'focus:bg-light-primary',
  'focus:px-4',
  'focus:py-2',
  'focus:text-light-on-primary',
  'focus:not-sr-only',
  'h-36',
  'h-44',
  'sm:grid-cols-2',
  'lg:grid-cols-3',
  'sm:flex-row',
  'w-[300px]',
];
