'use strict';

// Palm facing the viewer, thumb on the left. (0, 0) is the wrist pivot.
window.magicWave = (() => {
  const ink = '#382058', mint = '#78f5bf', cream = '#fff8df';
  // Base x/y, width, length and spread at rest and at full extension.
  const fingers = [
    [-23.4, -44, 8.0, 38, -.20, -.13],
    [ -7.3, -47, 8.1, 43, -.05, -.03],
    [  8.6, -45, 7.8, 38,  .13,  .08],
    [ 23.7, -40, 7.2, 30,  .32,  .17]
  ];
  return function magicWave(ctx, x, y, scale=1, angle=0, flex=0) {
    if (!scale) return;
    const f = Math.max(-1, Math.min(1, flex));
    const pen = (d, color, width) => {
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.stroke(typeof d === 'string' ? new Path2D(d) : d);
    };
    const fill = (d, color) => {
      ctx.fillStyle = color;
      ctx.fill(typeof d === 'string' ? new Path2D(d) : d);
    };
    const gradient = (x1,y1,x2,y2,...palette) => {
      const g = ctx.createLinearGradient(x1,y1,x2,y2);
      palette.forEach((color,i)=>g.addColorStop(i/(palette.length-1),color));
      return g;
    };
    const contour = (d, color) => {
      pen(d,ink,7);
      pen(d,mint,4.9);
      pen(d,ink,2.2);
      fill(d,color);
    };
    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(angle);
    ctx.scale(scale,scale);
    ctx.lineJoin = ctx.lineCap = 'round';
    const palm = new Path2D();
    palm.moveTo(-19,1);
    // Allow the thumb pad to roll away from the index finger on the upswing.
    const tx=-47-5*f, ty=-43+3*f;
    palm.bezierCurveTo(-31,-9,-31,-14,tx-4,ty+10);
    palm.bezierCurveTo(tx-15,ty-4,tx+1,ty-11,tx+9,ty+1);
    palm.quadraticCurveTo(-28,-28,-31.4,-44);
    const digits=fingers.map(([bx,by,r,len,fan,spread],i)=>{
      const a=fan+spread*f;
      const h=len+(i===1?1.8:3)*f;
      const X=bx+(h-r)*Math.sin(a), Y=by-(h-r)*Math.cos(a);
      const dx=r*Math.cos(a), dy=r*Math.sin(a);
      if (i) palm.quadraticCurveTo(bx-r-.2,by+5,bx-r,by);
      palm.quadraticCurveTo(bx-r-1,by-10,X-dx,Y-dy);
      palm.bezierCurveTo(X-dx+1.33*dy,Y-dy-1.33*dx,
                         X+dx+1.33*dy,Y+dy-1.33*dx,X+dx,Y+dy);
      palm.quadraticCurveTo(bx+r+1,by-10,bx+r,by);
      return {bx,by,X,Y,a,r};
    });
    palm.bezierCurveTo(33,-18,26,-10,19,2);
    palm.quadraticCurveTo(-2,7,-19,1);
    palm.closePath();
    contour(palm,gradient(-14,-71,12,1,'#fffdf1','#fff3d8','#fff7e8','#d2b9eb'));
    ctx.save();
    ctx.clip(palm);
    fill('M26 -50Q33 -18 5 -7Q-9 0 -19 -5L-19 4H37V-46Z','#8d5bbc75');
    for(const [i,d] of digits.entries()) {
      const {bx,by,X,Y,a,r}=d;
      ctx.save();
      ctx.translate(X,Y);
      ctx.rotate(a);
      const h=Math.hypot(bx-X,by-Y);
      const side = new Path2D();
      side.moveTo(r*.32,-r*.93);
      side.quadraticCurveTo(r*.83,0,r*.38,h-9);
      side.quadraticCurveTo(r*.4,h-3,r-.5,h+2);
      side.lineTo(r+1.3,-r);
      fill(side,'#ac84ce87');
      pen('M-4 4 Q-5 -3 0 -4','#ffffff',2.75);
      const joint=new Path2D();
      joint.moveTo(-4,h*.55);
      joint.quadraticCurveTo(0,h*.55-2,3,h*.55);
      pen(joint,'#ac7cbf',1.65);
      ctx.restore();
      if(i) {
        const crease=new Path2D();
        crease.moveTo(bx-r,by-5);
        crease.quadraticCurveTo(bx-r-.6,by+3,bx-r+1,by+5);
        pen(crease,'#734490',2.3);
      }
    }
    const pad=new Path2D();
    pad.moveTo(tx+8,ty);
    pad.bezierCurveTo(tx+20,ty+19,-4,-32,-7,-9);
    pad.bezierCurveTo(-17,-3,-28,-8,-37,-18);
    fill(pad,'#b68ad24d');
    pen('M-31 -32 C-19 -26 -10 -29 -7 -13','#74418b',2.5);
    pen('M-24 -24 Q-16 -21 -14 -15','#fffdf3',3.3);
    pen('M-16 -32 Q1 -39 20 -30','#9060a8',2.25);
    pen('M-2 -19 Q6 -26 15 -24','#ac79b8',1.9);
    pen('M-6 -6 Q3 -4 10 -8','#fffaf2',2.6);
    ctx.restore();
    // Split satin cuff with a faceted red diamond, visible at thumbnail size.
    const cuff='M-21 -6 Q-1 0 21 -6 L24 9 Q0 16 -24 9Z';
    contour(cuff,gradient(-23,0,24,3,'#a47dcb',cream,'#fffdf7','#d4bfea','#916cb8'));
    pen('M-20 6L-13 7 M13 7L20 6','#7b5099',2);
    const stud='M0 -6L10 4L0 14L-10 4Z';
    fill(stud,'#ec2449');
    pen(stud,ink,2.4);
    fill('M0 -4L0 4L-8 4Z','#ff8a87');
    fill('M8 4L0 12V4Z','#ad1238');
    pen('M-5 3L-1 -1','#fff0cd',1.8);
    ctx.restore();
  };
})();
