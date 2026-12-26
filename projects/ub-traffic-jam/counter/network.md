# Аюулгүй тоолуурын сүлжээ · A safer counter network

**Status:** plan, 2026-12-26. No device exists yet and nothing has been counted.
**Video, 1 minute:** [Монгол](https://badrallll.github.io/moss/sim/video/moss-counter-mn.mp4) · [English](https://badrallll.github.io/moss/sim/video/moss-counter-en.mp4). Every number in it is an invented example.

[Монголоор](#монголоор) · [In English](#in-english)

## Монголоор

**Гол санаа: зураг төхөөрөмжөөс хэзээ ч гарахгүй. Зөвхөн тоо гарна.**

### Хэрхэн ажиллах вэ

- **Харна, тоолно, мартана.** Төхөөрөмж машин, автобусыг тоолоод зургийг санах ойгоос шууд устгана. Бичлэг ч, шууд дамжуулалт ч байхгүй. Бид ч харж чадахгүй.
- **Зөвхөн зам.** Тоолохын өмнө замаас бусдыг харлуулна: цонх, хаалга, явган хүний зам.
- **Дотор, цонхны цаана.** Хэн ч өндөрт авирахгүй, гудамжинд ажиллахгүй. Төхөөрөмж ч хөлдөхгүй.
- **Айл нууц хэвээр.** Нийтийн зураг дээр уулзварын нэр л гарна. Сайн дурынхны нэр, хаяг гарахгүй.
- **Хойшлуулж, бөөрөнхийлнө.** Тоо 15 минутын дараа нийтлэгдэнэ. Хэт цөөн тоог нууна. Ингэснээр нэг машиныг дагах боломжгүй.
- **Халдахад хэцүү.** Төхөөрөмж зөвхөн гадагш илгээнэ, интернэтээс орох хаалга нээхгүй. Төхөөрөмж бүр өөрийн түлхүүртэй, түүнийг нь хааж болно. Код нь нээлттэй.
- **Хөршүүд бие биеэ шалгана.** J16-аас гарсан машин J13-д ирэх ёстой. Тоо зөрвөл «намайг шалга» гэж тэмдэглэнэ.
- **Сайн дурынхан өөрөө шийднэ.** Ил харагдах тэмдэг, унтраах товчтой. Хүссэн үедээ гарч болно.

### Дараалал

1. Гараар тоолно.
2. J13 дээр нэг төхөөрөмж тавьж, гар тооллоготой харьцуулна.
3. Таван төхөөрөмжийг хоёр долоо хоног ажиллуулна.
4. Хүн бүрд нээнэ.

**Зогсоох дүрэм:** хуулийн асуултад хариу ирэх хүртэл гудамж руу харсан төхөөрөмж тавихгүй. Хариу нь «болохгүй» бол гар тооллого үргэлжилнэ.

## In English

**The idea: the picture never leaves the device. Only numbers do.**

### How it works

- **Look, count, forget.** The device counts cars and buses, then drops the picture from memory. No recording and no live view, not even for us.
- **Road only.** Everything outside the road is blacked out before counting: windows, doors, pavements.
- **Indoors, behind a window.** Nobody climbs or works on the street, and the device stays warm.
- **Homes stay private.** The public map names the junction, never the volunteer or their address.
- **Late and rounded.** Numbers are published 15 minutes late and very small counts are hidden, so nobody can follow one car.
- **Hard to attack.** The device only sends out and opens nothing to the internet. Each has its own key, which can be switched off. The code is public.
- **Neighbours check each other.** Cars that leave J16 should reach J13. If the numbers disagree, the device is marked "check me".
- **The volunteer is in charge.** A visible sign, one switch to turn it off, and they can leave at any time.

"Network" here means the devices back each other up through the internet. They need no radio link between homes.

### Order

| Step | What happens |
|---|---|
| 1 | People count by hand |
| 2 | One device at J13, compared with a hand count |
| 3 | Five devices for two weeks |
| 4 | Open to everyone |

Pass marks are in the [counter plan](README.md#steps).

**Stop rule:** no device faces a street until the legal question is answered. If the answer is no, hand counting continues.

### What we do not know yet

- **The law.** Whether a camera that saves nothing still counts as a recording device under article 27 of the personal data law.
- **Windows.** Reflections, frost and dirty glass may spoil the count, most of all at night.
- **Small junction errors.** Cars also turn off or park between J16 and J13, so neighbours will never match exactly. We need real counts to set the limit.
- **Radar.** A radar counter cannot see faces or plates, so it is worth testing beside the camera. It may confuse buses with trucks and work badly through glass.

## The video

`film/index.html` draws every frame, so anyone can change it. Open it in a browser to watch (`?lang=en` for English, `?t=25` to start at a second).
The streets are from OpenStreetMap. The cars in the first scene come from one [square simulation](../03-solution-simulation/square-3d/) run with assumed traffic.
The music is made by `film/make_audio.py`, with no samples.

```bash
cd projects/ub-traffic-jam/counter/film
uv run --with numpy make_audio.py music.wav
PAGE=index.html ARGS='&lang=mn' CRF=23 node ../../03-solution-simulation/no-signal-junction/render-video.js picture.mp4
ffmpeg -i picture.mp4 -i music.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart ../../../../docs/sim/video/moss-counter-mn.mp4
```
