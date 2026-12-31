---
name: "website-creation"
description: "Создание современных лендингов и сайтов — от vanilla HTML до React+Tailwind (Lovable-style). Триггеры: «создай сайт», «landing page», «website»"
full_description: "Создание современных лендингов и сайтов — от vanilla HTML до React+Tailwind (Lovable-style). Триггеры: «создай сайт», «landing page», «website»"
---


# Website Creation

**Не начинай вёрстку сразу** — сначала выбери режим и предложи его пользователю (1-2 предложения почему + стиль/шрифты/палитра из таблиц ниже).

## Выбор режима

- **Mode A (Vanilla HTML)** — один файл, простая промо-страница, «быстро сверстай», без роутинга и компонентной архитектуры.
- **Mode B (React + Tailwind, Lovable-style)** — многостраничник, shadcn/ui-компоненты, роутинг/состояние/API, «как в Lovable», «продакшн».

Пользователь не уточнил: один файл → A (`modern`); «сделай красиво» / «как в Lovable» → B.

### Автоподбор стиля

| Тип задачи | Mode | Стиль/Палитра | Шрифты |
|------------|------|--------------|--------|
| Лендинг стартапа/SaaS | A/B | Bright (purple + white) | Nunito + Inter |
| Портфолио/резюме | B | Dark moody (gold + black) | Cormorant Garamond + Inter |
| Travel/lifestyle | B | Warm (terracotta + beige) | Playfair Display + Inter |
| Корпоративный B2B | A | Corporate (navy + white) | Space Grotesk + Inter |
| Образование/дети | B | Bright + gradients | Nunito + Inter |
| Промо/event | A | Bold (контрасты, крупный текст) | Unbounded + Manrope |
| Luxury/fashion | B | Dark + minimal | Cormorant Garamond + Inter |
| Tech/developer | A | Dark-tech (neon accents) | JetBrains Mono + Inter |
| Магазин/каталог | B | Clean light | Inter + Inter |

## Mode B: Lovable-конвенции

Стек: React 18 + TS + Vite, Tailwind + `tailwindcss-animate`, shadcn/ui (Radix), React Router, React Query, **Lucide React** (не Font Awesome). Анимации: IntersectionObserver-reveal или Framer Motion.

Всегда 2 шрифта — display (заголовки) + body: `fontFamily: { display: ['"Playfair Display"', 'Georgia', 'serif'], body: ['"Inter"', 'sans-serif'] }`.

Цвета — shadcn-конвенция, всё через HSL CSS vars. Три обкатанные палитры:

```css
/* Warm (travel, food):      --background: 35 25% 96%; --foreground: 20 15% 12%; --primary: 14 55% 53%; --card: 30 20% 94%; */
/* Dark Moody (portfolio):   --background: 0 0% 4%;    --foreground: 40 10% 85%; --primary: 38 92% 55%;  --card: 0 0% 7%;   */
/* Bright Youth (edu, SaaS): --background: 250 20% 98%; --foreground: 250 30% 12%; --primary: 262 83% 58%; --card: 0 0% 100%; */
```

Анатомия лендинга (8-12 секций): Header (fixed, blur, transparent→solid) → Hero (fullscreen, gradient overlay, CTA) → Stats с counter → How It Works (3 шага) → Products/Services (hover-карточки) → About → Testimonials ×3 → Email/CTA форма → FAQ (Accordion) → Final CTA → Footer.

Ритм: секции `py-24 md:py-32 px-6`; типографика Hero `text-4xl…lg:text-7xl`, H2 `text-3xl md:text-4xl`, labels `text-xs tracking-[0.35em] uppercase text-primary`.

**Код-сниппеты паттернов** (hero, header, card hover, 3 подхода к анимациям, counter, timeline, декор, гриды) → `references/lovable-patterns.md`.


## Mode A: Vanilla HTML

- Библиотека эффектов: `~/.gemini/config/skills/landing-page-effects/SKILL.md` (50+ эффектов, 15 шрифтов, палитра) — открывай её, когда нужен эффект, шрифт или палитра, а не изобретай своё.
- Чеклист: 2-3 шрифта + CSS-переменные · scroll reveal (IntersectionObserver) · hover на кнопках/карточках · grain overlay / animated gradient · mobile-first responsive · опц. preloader и custom cursor.
- Vanilla-инструменты: GSAP + ScrollTrigger (сложные анимации), Three.js (3D), Lenis (smooth scroll).

## Known Gotchas

- **Playwright `goto(wait_until='networkidle')` на страницах Tilda с внешним S3-бандлом может таймаутиться из-за сброса TCP к `static.tildacdn.com`** → **Fix:** Использовать `wait_until='domcontentloaded'` + `wait_for_selector('#web-root.ready')` и фильтровать ошибки `static.tildacdn.com` / `jQuery is not defined` по baseline.
