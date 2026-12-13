const assert = require('node:assert/strict');
const fs = require('node:fs');

// ReadNvUniProp registers each shape before ReadGroupShapeMain checks its ID.
// The existing connection map (Vba) therefore also contains the shape itself.
function preserveSlideIds(shapes, byId) {
  const first = new Map();
  const duplicates = [];
  function visit(shape) {
    const props = shape.AHa && shape.AHa();
    if (props && props.id != null) {
      if (props.id === 1 || first.has(props.id)) duplicates.push(shape);
      else first.set(props.id, shape);
    }
    if (shape.Fb) shape.Fb.forEach(visit);
  }
  shapes.forEach(visit);

  // Reserve 1 for the slide root and all original IDs, including later siblings.
  let free = 2;
  for (const shape of duplicates) {
    const props = shape.AHa();
    if (first.has(props.id)) byId[props.id] = first.get(props.id);
    else delete byId[props.id];
    while (first.has(free)) ++free;
    props.os(free);
    byId[free++] = shape;
  }
}

const file = process.argv[2];
const source = fs.readFileSync(file, 'utf8');
const before = 'var y=t.AHa();null!==t.DSb()&&null!==y&&this.Vba[y.id]&&y.os(AscCommon.f2b());p[p.length]=t}break;default:k.Sf()}k.De(q);return p';
assert.equal(source.split(before).length, 2, 'Expected the 9.3.0-138 ReadGroupShapeMain loader exactly once');
const after = 'p[p.length]=t}break;default:k.Sf()}k.De(q);(' + preserveSlideIds + ')(p,this.Vba);return p';
fs.writeFileSync(file, source.replace(before, after));
