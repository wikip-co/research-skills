export const state = ({stage}) => ({
  "start": "Inspect target",
  "no": "Keep unrelated entry",
  "yes": "Identify owned symlink",
  "work": "Check skill path",
  "check": "Confirm exact link",
  "done": "Remove owned link",
  "failed": "Check unsuccessful"
})[stage];
export const group = ({stage}) => stage === "done" ? "Complete" :
  ["no","failed"].includes(stage) ? "Other path" : "In progress";
export const colors = {"In progress":"blue","Other path":"orange",Complete:"teal"};
export const step = (action, from, to) => ({
  LinkChanged: "Different target",
  Gate: to.ownedLink ? "ownedLink" : "otherwise",
  Work: "proceed", Check: "check result",
  Finish: to.checked ? "pass" : "fail", Stop: "end",
})[action];
