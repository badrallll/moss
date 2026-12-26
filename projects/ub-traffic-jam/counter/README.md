# MOSS тоолуур: traffic counter plan

**Status:** plan, 2026-12-26. Nothing has been counted yet.

**Товчхондоо:** Сайн дурынхан машин, автобусыг тоолж, MOSS зөвхөн тоог нь цуглуулна. Бичлэг, царай, улсын дугаар
хадгалахгүй. Эхлээд гараар тоолно. Төхөөрөмжийг хуулийн шаардлага тодорхой болсны дараа л тавина.

**[A safer counter network](network.md)**: how the devices would protect people, with a 1-minute video.

## The question

**In the evening peak, which junction blocks first: the Central Post Office (J13) or the square's south-east corner (J16)?**

One clear question tells volunteers when they are done. "Cameras across the city" does not.

## Steps

| Step | What happens | Go on when |
|---|---|---|
| **A. Count by hand** | Volunteers count on the street for 15 minutes, or note what they see in a public camera view | 10 people have counted, and two people at the same place differ by less than 10 % |
| **B. One device** | One test device at J13, next to a hand count | Cars and buses are both within 10 % of the hand count, also in the dark and in snow |
| **C. Five devices** | J13, J16, J05, J01 and one more place | They run for two weeks without daily repairs |
| **D. Open to everyone** | The setup guide is published | A stranger sets one up using only the guide |

If step B is not allowed, step A goes on without it.

## What a short camera view can tell

[ubtraffic.mn](https://ubtraffic.mn) shows public street cameras. A view closes after about 20 seconds.

| Measure | Use it? |
|---|---|
| Is the middle of the junction blocked? How long is the queue? | Yes |
| Is a bus stuck? | Yes, if the camera shows the bus lane |
| Cars per hour | No. One view may show only red or only green. In a rough simulation, 10 views in an hour were typically about 25 % wrong and 30 views about 14 % |

A person opens the camera, watches and writes the answer down. We save no video and no screenshots. **No program collects
from these cameras unless the Traffic Control Centre agrees.** We [asked on 22 December 2026](../01-understand/requests.md).

## Rules for any device

1. It counts on its own and sends only numbers. It never saves or sends video, faces or number plates.
2. A clear sign tells people it is there.
3. It has its own key, so one bad device can be switched off without touching the others.
4. A device that stops sending shows as "offline", never as zero cars.
5. A 15-minute hand count checks each device before its numbers are used.
6. The public map names the junction, never the volunteer's home.
7. The code and the numbers are open. Any brand of camera or sensor may be used.

**No device looks at a street until we know what Mongolian law asks of volunteers.** Article 27 of the personal data law
covers recording devices, including those used for traffic.

## Help

Hand counting needs no equipment. Until the counting page is ready, use the open tasks:
[time your commute](https://github.com/badrallll/moss/issues/2) or [photograph a junction](https://github.com/badrallll/moss/issues/1).
