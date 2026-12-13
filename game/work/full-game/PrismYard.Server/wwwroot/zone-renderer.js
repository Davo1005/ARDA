import {zoneMarkFaces} from "./assets/worlds/zone-mark.js";

const noFaces = [];

// Snapshots may update occupancy and score many times without changing the painted mesh.
export class ZoneRenderer {
  facesFor(zone, heightAt) {
    if (!zone) return noFaces;
    const {x, z, radius, status, owner} = zone;
    const last = this.last;
    if (!last || heightAt !== last.heightAt || x !== last.x || z !== last.z ||
        radius !== last.radius || status !== last.status || owner !== last.owner) {
      this.last = {x, z, radius, status, owner, heightAt, faces:zoneMarkFaces(zone, heightAt)};
    }
    return this.last.faces;
  }
}
