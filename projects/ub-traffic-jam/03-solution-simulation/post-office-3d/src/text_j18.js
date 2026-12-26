// Texts of the north-west corner of the Square that differ from the Post Office page: [Mongolian, English].
import { TXT as BASE } from './text.js';
export const TXT = { ...BASE,
  title: ["Талбайн баруун хойд уулзвар", "North-west corner of the Square"], camClock: ["Цэцэрлэгээс", "From the park"], camStop: ["Хойноос", "From the north"],
  firstSub: ["4 хямд шийдлийн боломжит бүх хослолыг туршсан. Алхам бүрд хамгийн их хэмнэх шийдлийг нэмэв. Алдсан цаг өнөөдрийнхөөс:", "I tested every possible mix of the four cheap fixes. Each step adds the one that saves the most. Time lost, against today:"],
  forBad: ["Сүүлийнх нь энгийн өдөр нэмэргүй, муу өдөрт хэрэгтэй. Голд осол гарвал алдсан цагийг {a}% багасгана. Зүүн гарц хаагдсан үед энд бараг нөлөөгүй.", "The last one gains nothing on an ordinary day. It is for bad days: it saves {a}% of the lost time when a crash stands in the middle. When the east exit is shut, it changes almost nothing here."],
  badNote: ["Осол: мөргөлдсөн машинууд голд 15 минут зогсоно. Хаалт: зүүн гарц 10 минут хаагдана.", "Crash: the crashed cars stand in the middle for 15 minutes. Exit shut: the road to the east is shut for 10 minutes."],
  realList: [
    ["Зам, зурвас, зогсох шугам, гарц: 2026.04.07-ны хиймэл дагуулын зургаар (0.3 м нарийвчлал), өөр 4 өдрийн зургаар шалгасан.", "Road edges, lanes, stop lines, crossings: traced from the satellite picture of 7 April 2026 (0.3 m per pixel) and checked on four other dates."],
    ["Машины урт, өргөн, жин, эргэлтийн радиус: үйлдвэрлэгчийн тоо.", "Length, width, weight and turning circle of the vehicles: makers’ numbers."],
    ["Дугуйн барьцалт, тоормос, мөргөлдөөн: физикийн хуулиар бодогдоно, хэн ч «нэвтэлж» гарахгүй.", "Tyre grip, braking and crashes follow physics. Nobody passes through anybody."],
    ["Барилга, модны байрлал: OpenStreetMap. Зарим барилгын өндөр нь ойролцоо.", "Places of buildings and trees: OpenStreetMap. The height of some buildings is approximate."],
  ],
  guessList: [
    ["Хэдэн машин хаанаас ирж, хааш эргэдэг. Энэ уулзварын тооллого олдоогүй, тул дарааллын уртыг хиймэл дагуулын зурагтай тааруулсан.", "How many cars come from where and turn which way. I found no count for this junction, so I matched the length of the queues to the satellite pictures."],
    ["145 секундын мөчлөг, 4 ээлж ногоон, явган хүний ногоон.", "The 145 second cycle, its four turns of green, and the green for people on foot."],
    ["Цагт хэдэн явган хүн гардаг. Хэдэн жолооч голыг хоосон үлдээдэг (30%).", "How many people walk across an hour. How many drivers keep the middle clear (30%)."],
    ["Хойноос чигээрээ явах 3 зурвас уулзварын цаана 2 болдог. Жолооч нар ээлжилж нийлдэг гэж үзсэн.", "Three lanes from the north become two behind the junction. I assume that drivers take turns there."],
    ["Дараагийн гэрлэн дохионы ногоон, мөс цасны барьцалт.", "The greens of the next signal, and the grip on snow and ice."],
    ["Энэ загвараар ослын тоог таамаглаж болохгүй.", "Do not use this model to count crashes."],
  ],
  sources: ["Барилга, мод: © OpenStreetMap-ийн хувь нэмэр оруулагчид (ODbL). Машины урсгал: миний таамаг. Нэг машинд суух хүн: JICA 2013. 3D: three.js.", "Buildings and trees: © OpenStreetMap contributors (ODbL). Traffic: my estimate. People per vehicle: JICA 2013. 3D: three.js."],
  places: {"palace": ["Төрийн ордон", "Government Palace"], "park": ["Ордны ард талын цэцэрлэг", "Park behind the Palace"], "museum": ["Чингис хаан музей", "Chinggis Khaan Museum"], "history": ["Үндэсний музей", "National Museum"], "police": ["Цагдаагийн ерөнхий газар", "Police headquarters"], "hospital": ["Нэгдсэн эмнэлэг", "Hospital"], "sambuuW": ["Самбуугийн гудамж", "Sambuu Street"], "sambuuE": ["Самбуугийн гудамж", "Sambuu Street"], "north": ["Сүхбаатарын гудамж", "Sukhbaatar Street"], "south": ["Сүхбаатарын гудамж", "Sukhbaatar Street"], "j17": ["Зүүн хойд уулзвар →", "North-east corner →"]},
};
