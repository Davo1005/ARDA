// Run on Node 22+ against the live client's movement modules.
import assert from "node:assert/strict";
import {MovementView} from "../work/full-game/PrismYard.Server/wwwroot/movement-view.js";
import {eyeHeight} from "../work/full-game/PrismYard.Server/wwwroot/movement-stance.js";

const figure = {id: "test", spawnSequence: 1, x: 0, y: 1, z: 0, yaw: 0, crouching: false};
const crouched = {...figure, crouching: true};
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-8, [a,b]);
for (const hz of [10,30,60,90,120,144,240]) {
  const movement = new MovementView();
  const eye = (p,ms) => eyeHeight(movement.sample(p,ms,true));
  near(eye(figure,0),2.33);
  near(eye(crouched,50),2.33);
  let previous = 2.33;
  for (let i=1;i*1000/hz<100;i++) {
    const value = eye(crouched,50+i*1000/hz);
    assert.ok(value<=previous && value>=1.95);
    previous=value;
  }
  near(eye(crouched,150),1.95);
  near(eye(figure,160),1.95);
  near(eye(figure,210),2.14);
  near(eye(crouched,210),2.14);
  near(eye(crouched,310),1.95);
  near(eye({...figure,spawnSequence:2},315),2.33);
  near(eye(crouched,800),1.95);
  assert.equal(movement.sample(figure,820,false),figure);
  near(eye(figure,825),2.33);
  assert.equal(figure.crouchFraction,undefined);
}
console.log('Seven camera rates passed including rapid reversals, spawn, pause and Explore.');
