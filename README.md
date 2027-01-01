# Subaru Trezia 1.4D: інтерактивний посібник

3D-посібник з обслуговування, ремонту й діагностики для Subaru Trezia 1.4D. Це те саме авто, що Toyota Verso-S: дизель 1ND-TV, робот MMT, 6 ступенів.

**Відкрити сайт: https://sergeyitaly.github.io/subaru-trezia/**

Сайт має дві мови: українську й англійську. Перемикач у правому верхньому куті.

> **In English:** an interactive 3D guide to maintenance, repair and diagnostics of the Subaru Trezia 1.4D (the same car as the Toyota Verso-S: 1ND-TV diesel, 6-speed MMT gearbox). [Open the site in English](https://sergeyitaly.github.io/subaru-trezia/?lang=en). Unofficial project, not connected with Toyota or Subaru; check safety-critical work against the official Toyota manual.

Працює в браузері комп'ютера й телефона, встановлювати нічого не треба. Для 3D потрібен інтернет.

## Історія авто

Я володію цією Trezia з 2018 року, перший власник був у Швейцарії. Ми з родиною дуже задоволені: авто економне й зрозуміле в експлуатації.

Щоб обслуговувати його професійно, я завжди читав інструкції й замовляв запчастини відповідно до них. Для діагностики й сервісу користуюся Techstream: наприклад, прокачував ним гідравлічний вижимний підшипник під час заміни зчеплення. Із цього досвіду й виріс посібник.

> **In English:** I have owned this Trezia since 2018; its first owner was in Switzerland. My family and I are very happy with it: it is economical and easy to live with. To look after it properly I have always read the instructions and ordered parts according to them. I use Techstream for diagnostics and service, for example to bleed the hydraulic clutch release bearing when replacing the clutch. This guide grew out of that experience.

## Що є на сайті

- **3D**: модель авто, двері, вікна, салон.
- **ТО**: покрокові роботи з моментами затягування й номерами деталей: олива, фільтри, гальма, підвіска, помпа, форсунки, EGR та інші.
- **Салон і керування**: лампи на панелі, перемикання робота, рушання, ініціалізація.
- **Діагностика**: пошук за кодом несправності, понад 400 записів із причинами й перевірками; робота з Techstream і Autel AP200; норми параметрів.
- **Запчастини**: деталі з цих робіт за номерами, з пошуком на prom.ua і dok.ua.

## Важливо

- Це неофіційний проєкт, не пов'язаний із Toyota чи Subaru. 3D-модель стилізована.
- Дані зібрано для одного виконання: кузов NLP121, 2011 рік, ліве кермо. Для іншого двигуна чи коробки номери й моменти можуть відрізнятися.
- Де джерела для цифри немає, про це написано в самому кроці. Роботи з гальмами, пружинами, паливом під тиском і подушками безпеки звіряйте з офіційним мануалом Toyota.
- Ремонтного мануала, каталогу деталей і посібника власника тут немає: права на них належать Toyota. Тому згадки їхніх сторінок подано текстом, без посилань. Повний ремонтний мануал Toyota надає офіційно, за підпискою: [toyota-tech.eu](https://www.toyota-tech.eu/).

## Статистика відвідувань

Сайт рахує відвідування через [GoatCounter](https://www.goatcounter.com/help/privacy): без cookie, IP-адреси не зберігаються. Коди й слова, які ви шукаєте, не надсилаються. Щоб вимкнути підрахунок у своєму браузері, один раз відкрийте [це посилання](https://sergeyitaly.github.io/subaru-trezia/#toggle-goatcounter).

## Що в репозиторії

| Шлях | Що це |
|---|---|
| `docs/` | готовий сайт для GitHub Pages; збирається скриптом, руками не правити |
| `index.html` | джерело сайту з 3D-моделлю й роботами; містить і вкладки, які працюють лише з локальними матеріалами |
| `docs-src/diagnostics/` | джерела довідника й бази кодів; `en/` — англійські сторінки |
| `docs-src/i18n/`, `i18n/` | англійські тексти: джерело і зібраний словник |
| `car.json` | опис виконання авто |
| `.claude/skills/toyota-manual-builder/` | скіл для Claude Code, який допомагає зробити такий посібник для іншої моделі Toyota |

## Скіл для іншої моделі

Скопіюйте теку `toyota-manual-builder` у `.claude/skills/` свого проєкту й попросіть Claude Code, наприклад: «створи керівництво з ремонту для Toyota Auris 1.4 D-4D». Матеріали Toyota скіл не містить: їх кожен збирає для свого авто сам.

## Ліцензія

Код, 3D-модель, тексти цього проєкту і скіл — за ліцензією [MIT](LICENSE): їх можна вільно використовувати, змінювати й поширювати, зберігши текст ліцензії та ім'я автора.

Ліцензія не поширюється на чуже: торгові марки й матеріали Toyota та Subaru, а також дані з їхніх документів (моменти, номери деталей, норми). Вони належать своїм власникам.

> **In English:** the code, 3D model, texts and the skill are under the [MIT License](LICENSE). It does not cover trademarks and materials of Toyota and Subaru, or data taken from their documents (torques, part numbers, specifications); these belong to their owners.
