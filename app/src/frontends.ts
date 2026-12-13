// Os instrumentos de tela que existem. Instrumento novo: implementar o contrato (instrumento.ts) e entrar nesta lista.
import { arco } from './Arco';
import { bateria } from './Bateria';
import { decks } from './Decks';
import { braco } from './Braco';
import { grade } from './Grade';
import { handpan } from './Handpan';
import { harpa } from './Harpa';
import { kalimba } from './Kalimba';
import { FRONTEND_IDS, guardado, type Frontend, type FrontendId } from './instrumento';
import { laminas } from './Laminas';
import { orgao } from './Orgao';
import { padXY } from './PadXY';
import { sanfona } from './Sanfona';
import { sopro } from './Sopro';
import { voz } from './Voz';
import { pads } from './Pads';
import { teclado } from './Teclado';

export const FRONTENDS: Frontend[] = [teclado, orgao, pads, bateria, braco, harpa, laminas, kalimba, handpan, sanfona, sopro, arco, voz, padXY, grade, decks];
export const frontend = (id: FrontendId): Frontend => FRONTENDS.find((f) => f.id === id) ?? teclado;
export const FRONTEND_G = guardado<FrontendId>('beatnator-frontend', 'teclado', FRONTEND_IDS);
