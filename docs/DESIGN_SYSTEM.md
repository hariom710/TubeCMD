# TubeCMD Design System

## 1. Philosophy

TubeCMD uses an original, minimal, Apple-inspired design system built with pure CSS3 custom properties and system typography. Visual polish comes from spacing, hierarchy, alignment, and contrast rather than heavy effects or animation libraries.

## 2. Color Tokens (`static/css/themes.css`)

### Light Theme (Default)
| Token | Value | Usage |
|---|---|---|
| `--bg` | `#FFFFFF` | Hero, header, inputs |
| `--bg-secondary` | `#F5F5F7` | Page background |
| `--surface` | `#FFFFFF` | Cards |
| `--code-bg` | `#F5F5F7` | Command preview box |
| `--text` | `#1D1D1F` | Primary text |
| `--text-dim` | `#6E6E73` | Secondary text |
| `--text-dimmed` | `#86868B` | Muted labels/prompts |
| `--border` | `#E8E8ED` | Subtle borders |
| `--accent` | `#0071E3` | Primary buttons, active selection |
| `--accent-hover` | `#0077ED` | Primary button hover |
| `--success` | `#248A3D` | Valid status / copy notice |
| `--danger` | `#D70015` | Validation errors / destructive actions |

### Dark Theme
| Token | Value | Usage |
|---|---|---|
| `--bg` | `#111111` | Hero, inputs |
| `--bg-secondary` | `#1C1C1E` | Page background |
| `--surface` | `#242426` | Cards |
| `--code-bg` | `#1C1C1E` | Command preview box |
| `--text` | `#F5F5F7` | Primary text |
| `--text-dim` | `#98989D` | Secondary text |
| `--border` | `#38383A` | Subtle borders |
| `--accent` | `#0A84FF` | Primary accent |
| `--success` | `#30D158` | Success state |
| `--danger` | `#FF453A` | Error state |

Themes (`light`, `dark`, `system`) persist in `localStorage` under `tubecmd_theme`.

## 3. Typography

- **Font stack:** `-apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`
- **Hero title:** `clamp(2.25rem, 4.5vw, 3.5rem)`, weight `700`, tight letter-spacing `-0.03em`
- **Section heading:** `clamp(1.125rem, 1.5vw, 1.25rem)`, weight `600`
- **Body / Inputs:** `15px–16px` (`1rem` on inputs to prevent iOS zoom)
- **Command preview:** `ui-monospace, "SF Mono", "Cascadia Code", Consolas, monospace`, `14px`

## 4. Layout & Border Radii

- **Workspace:** Two-column desktop layout (`1280px` max width, `1.5fr` / `1fr` split) with sticky right command workspace. Single-column below `1024px`.
- **Border radii:** Cards `20px`, Controls/Inputs/Buttons `12px`, Segmented controls `10px`, Preset chips/Badges `9999px` (pill).
- **Spacing scale:** `4px, 8px, 12px, 16px, 24px, 32px, 48px, 64px`.

## 5. Accessibility & Transitions

- Semantic landmarks (`<header>`, `<main>`, `<aside>`, `<footer>`), native `<dialog>` modals, `aria-live="polite"` status and error regions, and `:focus-visible` outlines.
- **Allowed transitions:** CSS-only transitions (`180ms`) for hover, focus, active press, and theme switching, disabled automatically under `@media (prefers-reduced-motion: reduce)`.
- **Prohibited:** External animation libraries (GSAP, Framer Motion, Three.js, WebGL), parallax, or neon/cyberpunk themes.
