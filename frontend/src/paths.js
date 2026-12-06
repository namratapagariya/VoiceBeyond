// Why: one list of valid paths, used by the guard and the choice page.
export const PATHS = ["parent", "self"];
export const isValidPath = (p) => PATHS.includes(p);