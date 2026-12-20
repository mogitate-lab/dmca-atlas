import summary from '../data/summary.json';
import yearly from '../data/yearly.json';
import monthly from '../data/monthly.json';
import claimants from '../data/claimants.json';
import notices from '../data/notices.json';
import groups from '../data/groups.json';
import industries from '../data/industries.json';
import events from '../data/events.json';
import dd from '../data/distribution.json';
import { dateShort } from './fmt.mjs';

export { summary, yearly, monthly, claimants, notices, groups, industries, events };
export const dist = dd.dist, validation = dd.validation;
export const YEARS = yearly.map((y) => y.year);
export const Y0 = YEARS[0], Y1 = YEARS[YEARS.length - 1];
export const byId = Object.fromEntries(claimants.map((c) => [c.id, c]));
export const lastShort = dateShort(summary.last);            // "Dec 4"
export const yearLabel = (y) => (y === Y1 ? `${y} (through ${lastShort})` : String(y));
export const BLOB = 'https://github.com/github/dmca/blob/master/';
export const noticeUrl = (p) => BLOB + p.split('/').map(encodeURIComponent).join('/');
export const NAMED_TOTAL = summary.named_notices;
