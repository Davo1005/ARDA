import { fiveSevenFinishes as finishes18, getFiveSevenFinish as model18 } from "./five-seven/index.js";
import { m4a4Finishes as finishes19, getM4A4Finish as model19 } from "./m4a4/index.js";
import { finishes as finishes20, getFinish as model20 } from "./r8-revolver/index.js";
import { finishes as finishes21, getFinish as model21 } from "./xm1014/index.js";
import { finishes as finishes22, getFinish as model22 } from "./aug/index.js";
import { desertEagleFinishes as finishes23, getDesertEagleFinish as model23 } from "./desert-eagle/index.js";
import { mp5SdFinishes as finishes24, getMP5SDFinish as model24 } from "./mp5-sd/index.js";
import { tec9Finishes as finishes25, getTec9Finish as model25 } from "./tec-9/index.js";
import { ump45Finishes as finishes26, getUmp45Finish as model26 } from "./ump-45/index.js";
import { awpFinishes as finishes27, getAwpFinish as model27 } from "./awp/index.js";
import { finishes as finishes28, getFinish as model28 } from "./mp7/index.js";
import { famasFinishes as finishes29, getFAMASFinish as model29 } from "./famas/index.js";
import { finishes as finishes30, getFinish as model30 } from "./galil-ar/index.js";
import { p250Finishes as finishes31, getP250Finish as model31 } from "./p250/index.js";
import { p90Finishes as finishes32, getP90Finish as model32 } from "./p90/index.js";
import { ak47Finishes as finishes33, getAK47Finish as model33 } from "./ak-47/index.js";
import { mac10Finishes as finishes34, getMac10Finish as model34 } from "./mac-10/index.js";
import { chromaCrescentFinishes as finishes35, getChromaCrescentFinish as model35 } from "./chroma-crescent/index.js";
import { chromaSailFinishes as finishes36, getChromaSailFinish as model36 } from "./chroma-sail/index.js";
import { chromaSpireFinishes as finishes37, getChromaSpireFinish as model37 } from "./chroma-spire/index.js";
import { chromaFoldFinishes as finishes38, getChromaFoldFinish as model38 } from "./chroma-fold/index.js";

const families = new Map([
  ["five-seven", { finishes: finishes18, getModel: model18 }],
  ["m4a4", { finishes: finishes19, getModel: model19 }],
  ["r8-revolver", { finishes: finishes20, getModel: model20 }],
  ["xm1014", { finishes: finishes21, getModel: model21 }],
  ["aug", { finishes: finishes22, getModel: model22 }],
  ["desert-eagle", { finishes: finishes23, getModel: model23 }],
  ["mp5-sd", { finishes: finishes24, getModel: model24 }],
  ["tec-9", { finishes: finishes25, getModel: model25 }],
  ["ump-45", { finishes: finishes26, getModel: model26 }],
  ["awp", { finishes: finishes27, getModel: model27 }],
  ["mp7", { finishes: finishes28, getModel: model28 }],
  ["famas", { finishes: finishes29, getModel: model29 }],
  ["galil-ar", { finishes: finishes30, getModel: model30 }],
  ["p250", { finishes: finishes31, getModel: model31 }],
  ["p90", { finishes: finishes32, getModel: model32 }],
  ["ak-47", { finishes: finishes33, getModel: model33 }],
  ["mac-10", { finishes: finishes34, getModel: model34 }],
  ["chroma-crescent", { finishes: finishes35, getModel: model35 }],
  ["chroma-sail", { finishes: finishes36, getModel: model36 }],
  ["chroma-spire", { finishes: finishes37, getModel: model37 }],
  ["chroma-fold", { finishes: finishes38, getModel: model38 }]
]);

export function finishFamily(deviceKey) {
  return families.get(deviceKey);
}
