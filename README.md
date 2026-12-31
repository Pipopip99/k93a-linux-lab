# K93a Linux Lab

**iPad 2 Mid 2012 · iPad2,4 · K93aAP · S5L8942X · 16 ГБ · iOS 9.3.5**

На 31 декабря 2026 г. разработчики показали рабочий стол Linux на этой ревизии с корневой файловой системой на компьютере. **Подтверждённого способа заменить iOS на внутреннем накопителе K93a не найдено. Тип NAND на исследуемом экземпляре не проверен.**

| Цель | Что известно |
|---|---|
| Запустить Linux из RAM | [Испытано на другой K93a](https://github.com/OrchardLinux/orchard/issues/1017#issuecomment-8082503076) с изменённой iOS 8.4.1. Для исходной iOS 9.3.5 повторение не подтверждено. |
| Сохранять Linux-файлы между сеансами | [Демонстрация USB-NBD и COW](https://github.com/olekkut/ipad2-k93a-orchard-linux/blob/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad/README.md) хранит изменения на компьютере. Для работы нужен кабель. |
| Читать и записывать внутреннюю память | [Orchard](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93a/device.toml#L51-L54) помечает обе возможности как отсутствующие. [Сообщение Cascadia](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-7268809060) заканчивается ошибкой VFL. |
| Отдать весь накопитель Linux | [Установщик](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/crates/flow/src/rules.rs#L279-L288) исключает ARM32. |
| Включать Linux без компьютера и дополнительного оборудования | Для K93a не подтверждено. Это отдельная задача даже при рабочей NAND. |

**USB-NBD реализован во [внешнем проекте olekkut](https://github.com/olekkut/ipad2-k93a-orchard-linux/tree/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad).** Ссылка дана для изучения. Явной лицензии на копирование в проверенной ревизии не найдено. В этом репозитории нет его кода, сервера, скриптов запуска, образов или снимков экрана. Собственная команда `cow` проверяет уже имеющиеся локальные файлы и не запускает USB-NBD.

## Что здесь есть

- [Исследование и первоисточники](docs/REPORT.ru.md) объясняют, почему данные о памяти расходятся и как связаны версии iOS и ядра.
- [План реализации](docs/NEXT.ru.md) разделяет пробный запуск, чтение, запись и холодный старт.
- [Воспроизведение](docs/REPRODUCE.md) описывает шесть офлайн-проверок и границы их применимости.
- [Результаты](evidence/main.json), [точные ревизии](evidence/lock.json) и [опыт с таблицами VFL](evidence/vfl-synthetic.json) можно проверить локально.
- [Фрагмент Kconfig](configs/k93a-usb-nbd.config) предназначен для эксперимента с RAM и USB-NBD. Сборка и загрузка не проверялись.
- [Черновик вопроса разработчикам](docs/UPSTREAM.md) подготовлен на английском. Сообщение не отправлялось.

## Быстрая локальная проверка

Требуется только уже установленный Python 3.9+ со стандартной библиотекой. Из корня репозитория можно запустить тесты и синтетическую модель.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m k93a.vfl
python3 -B -m k93a --help
```

Утилиты не содержат команд доступа к USB, сетевого клиента, установщика, прошивок, ключей или кода записи на накопитель. Код возврата 0 означает, что конкретная проверка выполнилась. Он не даёт разрешения на загрузку или установку. Не используйте файлы для `iPad2,1` или `iPad2,5` как замену компонентам K93a.

## English summary

This independent project tracks Linux feasibility for **iPad2,4**. Orchard has a working RAM and USB-NBD path on reported units. Internal storage remains disabled on this board. The NAND type of the target unit is unknown. USB-NBD is an [external reference](NOTICE.md#external-usb-nbd-project). This repository contains offline checks and a synthetic VFL experiment. It cannot flash, install, connect to a device or start a network service. See [reproduction notes](docs/REPRODUCE.md) and the [upstream discussion draft](docs/UPSTREAM.md).

## Публикация

**[MIT](LICENSE) распространяется только на собственные материалы K93a Linux Lab.** [Уведомления и первоисточники](NOTICE.md) перечисляют условия внешних проектов. Права на их код, документацию, изображения и торговые марки не передаются. Репозиторий не связан с Apple, Orchard или Cascadia. Перед публикацией см. [правила работы с данными](CONTRIBUTING.md).
