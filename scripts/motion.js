// Character animation and narration captions for the vertical renderer.
// Artwork uses a 540 x 960 design grid. Time is local to the current scene.
function createMotionRenderer(ctx, drawNeuralHead) {
  const actions = {
    attention: [
      'search',
      'reveal',
      'chime',
      'call',
      'answer',
      'listening',
      'compare',
      'harder',
      'magnify',
      'wave',
      'notice',
      'replay',
    ],
    conversation: [
      'doubt',
      'delight',
      'split',
      'perspectives',
      'interview',
      'guess',
      'reply',
      'rewind',
      'stumble',
      'listen',
      'draft',
      'invite',
    ],
    memory: [
      'sink',
      'kitchen',
      'dance',
      'photo',
      'recall',
      'diary',
      'ride',
      'mixed',
      'nostalgia',
      'return',
      'player',
      'share',
    ],
  };
  let labels = {};
  function copy(text) {
    return Object.hasOwn(labels, text) ? labels[text] : text;
  }
  const ink = '#0d0d12',
    shade = '#1d1e25',
    grey = '#9697a3',
    white = '#f6f5f1',
    amber = '#ffb539',
    lineGrey = '#62636e';
  const pi = Math.PI,
    tau = pi * 2,
    { sin, cos } = Math;
  const unit = (x) => Math.max(0, Math.min(1, x));
  const rise = (t, start = 0, length = 0.5) => 1 - (1 - unit((t - start) / length)) ** 3;
  const glide = (t, start = 0, length = 0.65) => 0.5 - 0.5 * cos(pi * unit((t - start) / length));
  const pop = (t, s = 0, d = 0.5) => 1 - cos(unit((t - s) / d) * 6) * (1 - unit((t - s) / d)) ** 3;
  function transform(x, y, angle, scale, draw) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.scale(scale, scale);
    draw();
    ctx.restore();
  }
  function alpha(a, draw) {
    ctx.save();
    ctx.globalAlpha *= unit(a);
    draw();
    ctx.restore();
  }
  function paint(fill, stroke, w = 1.5) {
    if (fill) {
      ctx.fillStyle = fill;
      ctx.fill();
    }
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = w;
      ctx.stroke();
    }
  }
  function oval(x, y, rx, ry, color, edge, w) {
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, tau);
    paint(color, edge, w);
  }
  function rect(x, y, w, h, r, color, edge, weight) {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    paint(color, edge, weight);
  }
  function path(data, color, edge, w = 1.5) {
    const shape = new Path2D(data);
    if (color) {
      ctx.fillStyle = color;
      ctx.fill(shape);
    }
    if (edge) {
      ctx.strokeStyle = edge;
      ctx.lineWidth = w;
      ctx.stroke(shape);
    }
  }
  function line(x, y, X, Y, color, w = 1.5) {
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(X, Y);
    paint(null, color, w);
  }
  function glow(x, y, r, color = amber, opacity = 0.22) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, color + '00');
    alpha(opacity, () => oval(x, y, r, r, g));
  }
  function label(str, x, y, size, color = white, max = 420, body = false) {
    str = copy(str);
    ctx.font = body ? '500 ' + size + 'px Roboto' : '700 ' + size + 'px "Bebas Neue"';
    ctx.fillStyle = color;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';
    ctx.fillText(str, x, y, max);
  }
  function sparkle(x, y, t, size = 8) {
    transform(x, y, 0.28 * sin(t * 4), size * (1 + 0.32 * sin(5 * t)), () =>
      path('M0 -1 Q.1 -.1 1 0 Q.1 .1 0 1 Q-.1 .1 -1 0 Q-.1 -.1 0 -1', amber),
    );
  }
  function bubble(x, y, str, t, start = 0, color = white) {
    const a = pop(t, start, 0.42);
    if (a < 0.01) return;
    transform(x, y + (1 - a) * 16 + 3 * sin(t * 2), 0, a, () => {
      ctx.font = '700 21px "Bebas Neue"';
      const w = Math.min(211, ctx.measureText(copy(str)).width + 27);
      rect(-w / 2, -19, w, 38, 14, ink, color, 1.6);
      path('M-18 18 L-25 32 L1 18', ink, color, 1.6);
      label(str, 0, 1, 21, color, w - 14);
    });
  }
  function rings(x, y, t, r = 80, color = amber) {
    for (let j = 0; j < 3; j++) {
      const q = (t * 0.66 + j / 3) % 1;
      alpha((1 - q) * 0.86, () => oval(x, y, r * q + 7, r * q + 7, null, color, 1.8));
    }
  }
  function city(t, shift = 0) {
    for (let j = -1; j < 9; j++) {
      const x = j * 78 - (shift % 78),
        y = 324 + 61 * sin(6.8 * j + 2);
      rect(x, y, 76, 558 - y, 0, '#14151b', '#393a44', 1);
      for (let k = 0; k < 3; k++)
        for (let h = 0; h < 4; h++)
          rect(
            x + 10 + 21 * k,
            y + 15 + h * 32,
            11,
            17,
            1,
            (k + h + j) % 7 === 0 ? '#6b5332' : '#25262f',
          );
    }
    line(0, 558, 540, 558, lineGrey);
    line(0, 607, 540, 607, '#41414c');
  }
  function light(x, y, t) {
    line(x, 212, x, y - 19, lineGrey);
    path('M' + (x - 22) + ' ' + y + ' l13 -19 h18 l13 19Z', shade, grey);
    oval(x, y, 20, 3, white);
    glow(x, y + 20, 88, amber, 0.11);
    const g = ctx.createLinearGradient(0, y, 0, y + 285);
    g.addColorStop(0, '#ffcf7c15');
    g.addColorStop(1, '#ffcf7c00');
    path('M' + (x - 20) + ' ' + y + ' h40 l88 285 h-216Z', g);
  }
  function wall(t, kind = 'room') {
    rect(22, 251, 496, 340, 4, '#10111695', '#393a43', 1);
    line(0, 591, 540, 591, lineGrey);
    line(0, 600, 540, 600, '#35353d');
    rect(53, 287, 146, 127, 2, '#191a23', lineGrey);
    for (let j = 0; j < 13; j++) oval(63 + ((j * 43) % 125), 298 + ((j * 23) % 101), 1, 1, '#88889a');
    oval(157, 321, 15, 15, '#dedcd2');
    oval(163, 316, 13, 13, '#191a23');
    line(126, 287, 126, 414, lineGrey, 2);
    line(53, 351, 199, 351, lineGrey, 2);
    line(45, 415, 207, 415, grey, 3);
    line(332, 348, 483, 348, lineGrey, 3);
    for (let j = 0; j < 6; j++)
      rect(340 + j * 13, 314 + (j % 3) * 5, 10, 32 - (j % 3) * 5, 1, shade, lineGrey, 1);
    rect(444, 316, 20, 31, 6, shade, lineGrey);
    rect(440, 311, 28, 6, 2, shade, lineGrey);
    light(268, 289, t);
    if (kind === 'kitchen') {
      rect(18, 476, 505, 118, 3, '#191a21', lineGrey);
      for (let i = 0; i < 4; i++) {
        rect(24 + i * 124, 488, 117, 98, 4, shade, lineGrey, 1);
        line(67 + 124 * i, 504, 97 + 124 * i, 504, grey, 3);
      }
    }
  }
  function figure(x, y, s, t, opt = {}) {
    const {
      face = 'happy',
      body = white,
      tilt = 0,
      look = 0,
      hair = false,
      walk = 0,
      talk = false,
      left = [-40, 105],
      right = [40, 105],
      scarf = false,
      bob = 0,
    } = opt;
    const v = sin(t * 2.65) * 2 + Math.abs(sin(t * 6)) * walk * 6 + bob;
    transform(x, y, 0, s, () => {
      oval(0, 155, 57, 6, '#0505089f');
      const step = sin(t * 5.7) * walk;
      for (const sign of [-1, 1]) {
        const toe = sign * (15 + step * 13),
          fy = 152 - Math.max(0, sign * cos(t * 6)) * walk * 13;
        path(
          'M' + sign * 13 + ' ' + (93 - v) + ' Q' + (sign * 15 + step * 9) + ' 124 ' + toe + ' ' + fy,
          null,
          body,
          12,
        );
        line(toe, fy, toe + 5, fy, body, 10);
      }
      transform(0, -v, tilt * 0.2, 1, () => {
        for (const [sign, hand] of [
          [-1, left],
          [1, right],
        ]) {
          const [hx, hy] = hand;
          const elbow = sign * (35 + 0.2 * Math.abs(hx)),
            ey = 63 + (hy - 60) * 0.46 + Math.min(15, Math.abs(hx) * 0.14);
          path('M' + sign * 21 + ' 60 Q' + elbow + ' ' + ey + ' ' + hx + ' ' + hy, null, body, 10);
          oval(hx, hy, 6.8, 6.8, body);
        }
        path('M-29 104 L-27 66 C-26 28 26 28 27 66 L29 104 Q0 110 -29 104Z', body);
        if (scarf) {
          path('M-20 44 Q0 55 20 44', null, amber, 7);
          path('M-11 50 l-3 21', null, amber, 7);
        }
        transform(0, 3, tilt + 0.032 * sin(t * 2.8), 1, () => {
          if (hair) oval(-13, -34, 13, 13, body);
          oval(0, 0, 31, 31, body, ink, 1.7);
          const blink = (t + 0.8 * s) % 3.3 > 3.15;
          for (const d of [-1, 1]) {
            const xx = d * 10 + look * 5;
            if (blink || face === 'joy') path('M' + (xx - 4) + ' 0 q4 -5 8 0', null, ink, 2.7);
            else oval(xx, -2, 2.85, face === 'wow' ? 5 : 3.65, ink);
            if (face === 'worry' || face === 'sad') line(xx - 4 * d, -12, xx + 4 * d, -8, ink, 2.1);
            if (face === 'joy') oval(xx + d * 4, 6, 4, 2, '#eda836a8');
          }
          if (opt.dad) {
            path('M-11 7 Q-7 0 -1 4 Q5 0 10 7 Q4 9 -1 7 Q-7 9 -11 7Z', ink);
          }
          const open = talk ? Math.max(0, sin(t * 15)) * 0.9 : 0;
          if (face === 'wow' || open > 0.2) oval(look * 4, 11, 4.5, 3 + open * 4, ink);
          else if (face === 'worry' || face === 'sad') path('M-6 14 Q0 8 7 14', null, ink, 2.5);
          else if (face === 'focus') line(-5, 11, 6, 11, ink, 2);
          else path('M-8 9 Q0 19 9 9', null, ink, 2.6);
        });
      });
    });
  }
  function brain(t, x = 263, y = 441, size = 119) {
    const a = rise(t, 0, 0.65);
    transform(x, y, 0, 0.85 + 0.15 * a + 0.03 * sin(t * 2), () => {
      drawNeuralHead(0, 0, size, t, 'active_firing', false);
      for (let j = 0; j < 8; j++) {
        const ang = j * 2.4 + t * 0.34,
          r = size * (0.93 + 0.25 * sin(j + t * 2));
        const px = cos(ang) * r,
          py = sin(ang) * r - 27;
        glow(px, py, 18, amber, 0.5);
        oval(px, py, 2.6, 2.6, amber);
      }
    });
  }
  function mug(x, y, s, t, hot = true) {
    transform(x, y, 0, s, () => {
      oval(16, -9, 8, 7, null, grey, 3);
      rect(-15, -24, 31, 26, 5, shade, white, 1.7);
      oval(0, -23, 15, 3, amber, white, 1.2);
      oval(0, 3, 24, 3, null, grey);
      if (hot)
        for (let j = 0; j < 3; j++) {
          const f = (t * 0.52 + j / 3) % 1;
          alpha(1 - f, () =>
            path('M' + (j * 7 - 8) + ' ' + (-29 - 27 * f) + ' q-6 -6 1 -12 t0 -11', null, white, 1.6),
          );
        }
    });
  }
  function mobile(x, y, s, a, draw) {
    transform(x, y, a, s, () => {
      rect(-86, -134, 172, 268, 19, ink, grey, 2);
      rect(-79, -125, 158, 247, 12, '#1a1b22', '#42444e');
      line(-15, -115, 15, -115, grey, 3);
      line(-18, 113, 18, 113, grey, 3);
      draw();
    });
  }
  function audioWave(x, y, t, color = amber, count = 31, scale = 1) {
    for (let j = 0; j < count; j++) {
      const h = scale * (4 + Math.abs(sin(j * 0.72 + t * 4) * cos(j * 0.34 - t * 2)) * 38);
      line(x + 6 * (j - count / 2), y - h, x + 6 * (j - count / 2), y + h, color, 3);
    }
  }
  function typeScene(scene, t) {
    ctx.save();
    ctx.scale(2, 2);
    const idx = scene.words.findLastIndex((w) => w.at <= t + 0.03);
    const lines = (scene.headline || '').toUpperCase().split(' ');
    ctx.font = '700 56px "Bebas Neue"';
    let rows = [''];
    for (const token of lines) {
      const last = rows.length - 1,
        next = (rows[last] + ' ' + token).trim();
      if (rows[last] && ctx.measureText(next).width > 418) rows.push(token);
      else rows[last] = next;
    }
    if (rows.length > 2) rows.splice(1, rows.length - 1, rows.slice(1).join(' '));
    const a = rise(t, 0, 0.34);
    const top = rows.length === 2 ? 138 : 165;
    rows.forEach((str, j) => {
      const shade = j === 1 || scene.accent ? amber : white;
      ctx.save();
      ctx.shadowColor = shade + '44';
      ctx.shadowBlur = 16;
      label(str, 262, top + 53 * j + 13 * (1 - a), 56, shade, 422);
      ctx.restore();
    });
    if (idx >= 0) {
      const words = scene.words;
      let groups = [],
        row = [];
      ctx.font = '500 25px Roboto';
      for (let k = 0; k < words.length; k++) {
        const test = [...row, k];
        if (
          row.length &&
          (ctx.measureText(test.map((v) => words[v].word).join(' ')).width > 393 || row.length === 6)
        ) {
          groups.push(row);
          row = [];
        }
        row.push(k);
      }
      groups.push(row);
      if (groups.length > 2 && groups.length % 2 === 1) {
        const last = groups.at(-1),
          previous = groups.at(-2);
        while (last.length < 3 && previous.length > 2) {
          const proposed = [previous.at(-1), ...last].map((k) => words[k].word).join(' ');
          if (ctx.measureText(proposed).width > 395) break;
          last.unshift(previous.pop());
        }
      }
      const current = groups.findIndex((row) => row.includes(idx)),
        page = Math.floor(current / 2) * 2;
      for (let j = page; j < Math.min(groups.length, page + 2); j++) {
        const indexes = groups[j];
        const widths = indexes.map((k) => ctx.measureText(words[k].word).width);
        const gap = 6,
          total = widths.reduce((x, y) => x + y, 0) + gap * (indexes.length - 1);
        let x = 262 - total / 2;
        for (let k = 0; k < indexes.length; k++) {
          const id = indexes[k],
            hot = id === idx;
          const pulse = hot ? 2.5 * sin(pi * unit((t - words[id].at) / 0.23)) : 0;
          label(
            words[id].word,
            x + widths[k] / 2,
            678 + 35 * (j - page) - pulse,
            25,
            hot ? amber : id < idx ? white : '#b2b2bc',
            400,
            true,
          );
          x += widths[k] + gap;
        }
      }
    }
    ctx.restore();
  }
  function act(scene, t) {
    ctx.save();
    ctx.scale(2, 2);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.rect(0, 228, 540, 412);
    ctx.clip();
    const action = scene.props.action;
    labels = scene.props.labels || {};
    const index = actions[scene.scene_type].indexOf(action);
    if (index === -1) throw new Error('Unknown action: ' + action);
    const push = 1 + 0.054 * glide(t, 0.18, scene.duration - 0.24);
    const dir = index % 2 === 0 ? 1 : -1;
    ctx.translate(265 + dir * 6 * sin(t * 0.92), 440);
    ctx.scale(push, push);
    ctx.translate(-265, -440);
    const draw = { attention: soundStory, conversation: gapStory, memory: songStory }[scene.scene_type];
    draw(action, t, scene);
    labels = {};
    ctx.restore();
  }
  function bell(x, y, t, s = 1) {
    transform(x, y, 0.23 * sin(t * 13) * Math.exp(-1.5 * Math.max(t, 0)), s, () => {
      glow(0, 0, 87, amber, 0.22);
      path('M-37 24 Q-25 12 -25 -9 C-25 -44 25 -44 25 -9 Q25 12 37 24 Z', shade, amber, 3);
      oval(0, -38, 4, 5, amber);
      oval(0, 32, 7, 6, amber);
      path('M-41 -22 Q-56 -6 -45 9 M41 -22 Q56 -6 45 9', null, amber, 2.5);
    });
  }
  function grid(t, answer) {
    for (let j = 0; j < 54; j++) {
      const x = 95 + (j % 9) * 42,
        y = 312 + Math.floor(j / 9) * 49;
      const en = rise(t, j * 0.004, 0.31);
      const hot = answer && j === 34;
      if (hot) {
        glow(x, y, 42);
        oval(x, y, 21 + 2 * sin(t * 6), 21 + 2 * sin(t * 6), null, amber, 2.5);
      }
      alpha(en, () => label(j === 34 ? '7' : '2', x, y + (1 - en) * 22, 36, hot ? amber : white));
    }
  }
  function keys(x, y, t) {
    transform(x, y, 0.3 * sin(t * 4), 1, () => {
      oval(0, 0, 8, 8, null, amber, 3);
      line(-4, 8, -14, 27, amber, 4);
      line(-12, 23, -18, 20, amber, 4);
      line(4, 8, 12, 29, amber, 4);
      line(11, 25, 17, 22, amber, 4);
      sparkle(10, -10, t);
    });
  }
  function searchRoom(t, action) {
    wall(t);
    const turn = glide(t, 1.25, 0.85),
      wave = sin(t * 8) * 12;
    rect(305, 293, 141, 298, 2, '#0c0d12', lineGrey, 2);
    rect(314, 301, 124, 289, 2, '#171820', lineGrey);
    figure(376, 415, 1.05, t, {
      hair: true,
      body: '#b0b1bd',
      look: -1,
      face: action === 'answer' ? 'worry' : 'happy',
      talk: action === 'call' || action === 'answer',
      left: action === 'wave' ? [-57, 4 + wave] : [-39, 88],
      right: [30, 90],
    });
    const seen = action === 'notice' || (action === 'wave' && turn > 0.5);
    const reach = sin(t * 3.2);
    figure(163 + reach * 9, 395, 1.19, t, {
      face: seen ? 'joy' : 'focus',
      look: seen ? 1 : -1,
      tilt: seen ? 0.1 : -0.33 + 0.1 * reach,
      left: [-64 + 17 * reach, 73 + 9 * reach],
      right: seen ? [61, 9 + wave] : [41 + 9 * reach, 67],
      scarf: true,
    });
    rect(22, 503, 240, 13, 3, shade, grey);
    for (const x of [31, 242]) line(x, 517, x, 590, lineGrey, 7);
    for (let j = 0; j < 3; j++) rect(50 + j * 7, 489 - j * 13, 68, 12, 2, shade, grey);
    rect(178 + 15 * reach, 474, 59, 28, 5, shade, grey);
    line(208 + 15 * reach, 474, 208 + 15 * reach, 502, lineGrey, 2);
    keys(145, 492, t);
    if (action === 'call' || action === 'answer')
      bubble(365, 339, action === 'call' ? 'HEY, SAM?' : 'I CALLED TWICE.', t, 0.5);
    if (action === 'answer') bubble(132, 305, 'YOU DID?', t, 2.15, amber);
    if (action === 'wave')
      for (let j = 0; j < 3; j++) line(289 + j * 9, 402, 275 + j * 15, 387 + wave * 0.25, amber, 2);
    if (action === 'notice') {
      bubble(172, 313, 'OH, HEY!', t, 0.4, amber);
      sparkle(282, 358, t, 10);
    }
  }
  function soundStory(action, t, scene) {
    if (action === 'search' || action === 'reveal' || action === 'replay') {
      transform(263, 426, 0, action === 'reveal' ? 1 - 0.16 * glide(t, 0.1, 0.6) : 1, () => {
        ctx.translate(-263, -426);
        grid(t, action === 'reveal' && t > 0.66);
      });
      if (action === 'search') {
        const f = unit((scene.duration - t) / 3);
        rect(83, 593, 358, 4, 2, lineGrey);
        rect(83, 593, 358 * f, 4, 2, amber);
        if (f < 1) label(String(Math.ceil(3 * f)), 263, 565, 25, amber);
      } else if (action === 'reveal') {
        alpha(rise(t, 1, 0.45), () => {
          bell(199, 590, t - 1, 0.55);
          audioWave(294, 590, t, amber, 17, 0.46);
        });
      } else {
        alpha(rise(t, 0.65, 0.45), () => {
          label('SOUND ON', 267, 596, 26, amber);
          audioWave(161, 595, t, white, 11, 0.4);
          audioWave(373, 595, t, white, 11, 0.4);
        });
      }
    } else if (action === 'chime') {
      const delay = t - (scene.effects?.find((effect) => effect.name === 'chime')?.at ?? 1.26);
      if (delay > 0) rings(262, 425, delay, 174);
      bell(262, 425, Math.max(0, delay), 1.65 + 0.25 * Math.exp(-4 * Math.abs(delay)));
      if (delay > 0) audioWave(262, 579, t, amber, 38, Math.exp(-delay * 1.45) + 0.15);
    } else if (['call', 'answer', 'wave', 'notice'].includes(action)) searchRoom(t, action);
    else if (action === 'listening') {
      brain(t, 242, 424, 125);
      const f = (t * 0.47) % 1;
      alpha(0.95 - f, () => audioWave(472 - f * 187, 400, t, amber, 12, 0.74));
      alpha(rise(t, 1.23), () => label('INATTENTIONAL DEAFNESS', 263, 602, 26, amber));
    } else if (action === 'compare' || action === 'harder') {
      const close = action === 'harder' ? glide(t, 0.22, 1.1) : 0;
      rect(75, 276, 378, 241, 9, ink, grey);
      line(266, 517, 266, 550, grey, 5);
      line(214, 550, 320, 550, grey, 5);
      const x = 264 + 27 * sin(t * 3),
        y = 392 + 10 * cos(3 * t);
      transform(x, y, action === 'harder' ? 0.26 * sin(t * 2) : 0, 1, () => {
        const h = 34 + 38 * close;
        line(-80, 0, 80, 0, white, 6);
        line(0, -h, 0, h, amber, 6);
      });
      if (action === 'compare' && t > 1.8)
        alpha(1 - rise(t, 2.45, 0.8), () => {
          rings(395, 326, t - 1.8, 44);
          bell(395, 326, t, 0.42);
        });
      label(
        action === 'compare' ? 'WHICH LINE IS LONGER?' : 'A SMALLER DIFFERENCE',
        264,
        591,
        26,
        white,
      );
    } else {
      const shift = glide(t, 0.78, 1.54);
      audioWave(260, 457, t, amber, 62, 0.82);
      const radius = 67 + shift * 74;
      oval(258, 443, radius, radius, ink, white, 2.4);
      ctx.save();
      ctx.beginPath();
      ctx.arc(258, 443, radius - 2, 0, tau);
      ctx.clip();
      grid(t + 1, false);
      ctx.restore();
      line(258 + radius * 0.7, 443 + radius * 0.7, 329 + radius * 0.7, 517 + radius * 0.7, grey, 11);
    }
  }
  function cafe(t) {
    wall(t);
    rect(52, 278, 147, 129, 1, '#15161e', lineGrey);
    line(128, 280, 128, 407, lineGrey);
    for (let j = 0; j < 21; j++) {
      const x = 62 + ((j * 47) % 126),
        y = 284 + ((j * 33 + t * 76) % 111);
      line(x, y, x - 3, y + 7, '#727480', 1);
    }
    for (let j = 0; j < 3; j++) rect(349 + j * 36, 375, 26, 43, 4, shade, lineGrey);
    line(331, 419, 473, 419, lineGrey);
  }
  function cafePair(action, t) {
    cafe(t);
    const sip = glide(t, 0.5, 0.72) * (1 - glide(t, 2.1, 0.62));
    const nervous = action === 'stumble';
    const nod = sin(t * 4) * 0.08;
    figure(168, 412, 1.14, t, {
      scarf: true,
      look: 1,
      face: nervous ? 'worry' : action === 'listen' ? 'focus' : 'happy',
      tilt: nervous ? -0.17 : nod,
      left: [-33, 94],
      right: [58 + sin(t * 4) * 9, 47 + sin(5 * t) * 14],
      talk: action !== 'listen',
    });
    figure(362, 411, 1.13, t + 0.3, {
      hair: true,
      body: '#cdced7',
      look: -1,
      tilt: -0.12 + nod,
      face: action === 'listen' ? 'happy' : 'joy',
      talk: action === 'listen',
      left: [-44 + 14 * sip, 77 - 49 * sip],
      right: [33, 96],
    });
    rect(123, 501, 281, 12, 3, shade, grey);
    line(266, 514, 266, 585, grey, 6);
    line(199, 585, 335, 585, grey, 5);
    mug(213, 496, 1, t);
    mug(311 + 17 * sip, 496 - 56 * sip, 1, t + 0.65);
    if (action === 'interview') bubble(262, 323, 'HOW WAS IT?', t, 0.74);
    if (action === 'stumble') bubble(168, 318, 'UH…  I, UM…', t, 0.4, amber);
    if (action === 'listen') {
      bubble(166, 321, 'HOW’S YOUR DAD?', t, 0.48, amber);
      bubble(363, 338, 'BETTER.', t, 2.3);
    }
  }
  function heart(x, y, t, s = 1) {
    transform(x, y, 0, s * (1 + 0.09 * sin(5 * t)), () =>
      path('M0 19 C-49 -9 -11 -33 0 -12 C11 -33 49 -9 0 19Z', amber),
    );
  }
  function gapStory(action, t, scene) {
    if (action === 'doubt' || action === 'delight') {
      const dir = action === 'doubt' ? 1 : -1,
        progress = glide(t, 0, scene.duration);
      city(t, dir * t * 44);
      const x = 260 + dir * (progress - 0.5) * 130;
      figure(x, 381, 1.35, t, {
        walk: 1,
        face: action === 'doubt' ? 'worry' : 'joy',
        look: dir,
        scarf: action === 'doubt',
        hair: action === 'delight',
        body: action === 'delight' ? '#cacbd7' : white,
        tilt: action === 'doubt' ? -0.08 : 0.12,
        left: [-33 + 14 * sin(t * 6), 97],
        right: [38 - 16 * sin(t * 6), 95],
      });
      bubble(
        x,
        290,
        action === 'doubt' ? 'DID I RAMBLE?' : 'THAT WAS FUN.',
        t,
        0.65,
        action === 'delight' ? amber : white,
      );
      if (action === 'delight') heart(x + 69, 355, t, 0.58);
    } else if (action === 'split') {
      city(t, 0);
      const spread = glide(t, 0.24, 1.65) * 59;
      const middle = 262 + 28 * cos(1.5 * t);
      path('M0 229 H' + (middle + 55) + ' L' + (middle - 36) + ' 640 H0Z', '#25262ed9');
      line(middle + 55, 229, middle - 36, 640, grey, 2);
      figure(202 - spread, 407, 1.09, t, { face: 'worry', scarf: true, walk: 1, look: -1 });
      figure(325 + spread, 407, 1.09, t, { face: 'joy', hair: true, walk: 1, look: 1 });
      bubble(147, 328, 'TOO MUCH?', t, 0.1);
      bubble(380, 328, 'AGAIN?', t, 0.8, amber);
    } else if (action === 'perspectives') {
      brain(t, 258, 432, 108);
      const q = glide(t, 0.7, 1.15);
      for (const d of [-1, 1]) {
        const x = 258 + d * (71 + 85 * q);
        oval(x, 403, 31, 31, d > 0 ? amber : white, ink, 2);
        for (const side of [-1, 1]) oval(x + side * 10, 400, 3, 3, ink);
        path('M' + (x - 8) + ' 414 q8 ' + d * 11 + ' 16 0', null, ink, 3);
      }
      label('YOUR GUESS', 124, 577, 23, white);
      label('THEIR ANSWER', 397, 577, 23, amber);
    } else if (['interview', 'stumble', 'listen'].includes(action)) cafePair(action, t);
    else if (action === 'guess' || action === 'reply') {
      const guessed = glide(t, 0.25, 0.89),
        actual = action === 'reply' ? glide(t, 0.54, 1.24) : 0;
      figure(129, 421, 0.9, t, {
        face: actual > 0.6 ? 'wow' : 'worry',
        scarf: true,
        look: 1,
        right: [55, 45 - 25 * actual],
      });
      figure(397, 421, 0.9, t, {
        hair: true,
        body: '#cecfd8',
        look: -1,
        face: 'joy',
        left: [-54, 40 + 11 * sin(t * 4)],
      });
      for (let j = 0; j < 2; j++) {
        const x = 219 + j * 85,
          h = j === 0 ? 99 * guessed : 169 * actual;
        rect(x - 27, 312, 54, 212, 20, '#16171c', lineGrey, 2);
        if (h > 0) rect(x - 21, 517 - h, 42, h, 16, j ? amber : white);
        if (j && actual < 0.12) label('?', x, 417, 40, grey);
        if (j && actual > 0.45) heart(x, 494 - h, t, 0.7);
      }
      label('GUESS', 219, 551, 21);
      label('REPLY', 304, 551, 21, amber);
      if (action === 'reply') label('A COMMON PATTERN', 260, 602, 22, grey);
    } else if (action === 'rewind') {
      const a = glide(t, 0.25, 1.25);
      transform(263, 425, 0.08 * (1 - a), 0.89 + 0.09 * a, () => {
        rect(-190, -125, 380, 250, 15, shade, grey);
        ctx.save();
        ctx.beginPath();
        ctx.rect(-181, -115, 362, 227);
        ctx.clip();
        transform(-262, -460, 0, 1, () => cafePair('stumble', Math.max(0.2, 4 - t * 1.25)));
        ctx.restore();
        for (const x of [-20, 16]) path('M' + x + ' 69 l30 -17 v34Z', amber);
      });
      line(91, 587, 431, 587, lineGrey, 3);
      oval(422 - 302 * a, 587, 8, 8, amber);
    } else {
      const en = glide(t, 0.05, 0.58);
      mobile(264, 454 + 82 * (1 - en), 1.28, -0.065 + 0.03 * sin(t * 1.8), () => {
        oval(0, -82, 14, 14, grey);
        label('SAM', 0, -53, 17);
        const str = copy(action === 'draft' ? 'I had a great time.' : 'Coffee next week?');
        const n = Math.min(str.length, Math.floor(Math.max(0, t - 0.3) * 10));
        const up = glide(t, 2.16, 0.48);
        rect(-68, 34 - 53 * up, 137, 32, 10, up > 0.55 ? amber : shade, grey, 1);
        label(str.slice(0, n), 0, 51 - 53 * up, 14, up > 0.55 ? ink : white, 124, true);
        if (action === 'invite')
          alpha(rise(t, 2.91, 0.4), () => {
            rect(-62, 30, 67, 29, 10, white);
            label('Yes!', -28, 45, 15, ink, 55, true);
            heart(28, 44, t, 0.62);
          });
        else {
          line(-58, 89, 58, 89, grey);
          label('↑', 55, 75, 20, amber, 27, true);
        }
      });
      if (action === 'invite' && t > 2.87) {
        sparkle(395, 385, t, 12);
        sparkle(124, 471, t + 0.3, 8);
      }
    }
  }
  function noteIcon(x, y, s, t) {
    transform(x, y, 0.12 * sin(t * 3), s, () => {
      glow(0, 0, 35, amber, 0.19);
      path('M-8 11 V-13 L11 -18 V6', null, amber, 3.3);
      path('M-8 -13 L11 -18 V-12 L-8 -7Z', amber);
      oval(-13, 11, 7, 5, amber);
      oval(6, 7, 7, 5, amber);
    });
  }
  function melody(t, x, y, dx, dy) {
    for (let j = 0; j < 5; j++) {
      const f = (j * 0.2 + t * 0.29) % 1;
      alpha(sin(f * pi), () =>
        noteIcon(x + dx * f, y + dy * f + 24 * sin(7 * f + 2 * t), 0.58 + 0.48 * f, t + j),
      );
    }
  }
  function kitchen(t) {
    wall(t, 'kitchen');
    rect(55, 289, 142, 122, 2, '#1e1f27', lineGrey);
    const sun = ctx.createRadialGradient(104, 366, 6, 104, 366, 117);
    sun.addColorStop(0, '#ffb74b42');
    sun.addColorStop(1, '#ffb74b00');
    rect(56, 290, 140, 120, 0, sun);
    oval(96, 358, 17, 17, amber);
    path('M55 405 L55 382 L82 364 L120 385 L160 363 L197 385 L197 411 H55Z', '#282834');
    line(126, 289, 126, 412, lineGrey, 2);
    line(53, 351, 199, 351, lineGrey, 2);
    path('M56 411 L197 411 L354 590 L166 590Z', '#ffbe5711');
  }
  function radio(x, y, t) {
    rect(x, y, 80, 51, 8, '#23252c', grey, 1.7);
    line(x + 65, y, x + 89, y - 34, grey, 2);
    oval(x + 25, y + 25, 17, 17, shade, lineGrey, 2);
    oval(x + 25, y + 25, 9 + 2 * sin(9 * t), 9 + 2 * sin(9 * t), ink, grey, 1);
    for (let j = 0; j < 5; j++) line(x + 49 + j * 5, y + 16, x + 49 + j * 5, y + 33, grey, 1);
    oval(x + 69, y + 8, 2.5, 2.5, amber);
  }
  function sink(t, back = false) {
    wall(t, 'kitchen');
    const a = glide(t, 1.28, 0.78),
      look = back ? sin(t * 2) : a;
    const plateX = 228 + (1 - a) * 9 * sin(t * 5),
      plateY = 458 - a * 18;
    figure(220, 379, 1.36, t, {
      scarf: true,
      face: back ? 'happy' : a > 0.47 ? 'wow' : 'focus',
      look,
      tilt: -0.17 + 0.34 * a,
      left: [-28, 55 - 14 * a],
      right: [35, 65 - 12 * a],
    });
    rect(14, 478, 512, 126, 3, '#18191f', lineGrey);
    rect(15, 475, 510, 11, 3, shade, grey);
    rect(117, 479, 176, 19, 5, ink, lineGrey);
    path('M109 474 V423 Q109 401 128 401 Q145 401 145 420 V427', null, grey, 8);
    for (let j = 0; j < 6; j++) {
      const q = (j * 0.16 + t * 1.6) % 1;
      oval(145 + 3 * sin(j * 4), 430 + q * 45, 1.6, 3.4, '#d0d6df');
    }
    transform(plateX, plateY, -0.16 + sin(t * 4) * 0.12, 1, () => {
      oval(0, 0, 39, 36, shade, white, 3);
      oval(0, 0, 30, 27, shade, grey, 1);
      oval(-36, -7, 9, 9, white);
      oval(36, 7, 9, 9, white);
      sparkle(21, -16, t, 6);
    });
    radio(377, 421, t);
    melody(t, 411, 427, -143, -126);
    for (let j = 0; j < 9; j++) {
      const f = (t * 0.43 + j / 9) % 1;
      alpha((1 - f) * 0.8, () =>
        oval(
          167 + 67 * sin(j * 3.6 + f) + f * 18,
          478 - 146 * f,
          3 + (j % 5),
          3 + (j % 5),
          null,
          grey,
          1.2,
        ),
      );
    }
  }
  function stack(x, y, t) {
    oval(x, y, 45, 7, white);
    for (let j = 0; j < 3; j++) oval(x, y - j * 7 - 5, 35, 8, '#704720', amber, 1.5);
    transform(x + 3, y - 24, 0.21, 1, () => rect(-8, -4, 16, 9, 2, '#ffe8a9'));
    for (let j = 0; j < 3; j++) {
      const f = (t * 0.61 + j * 0.33) % 1;
      alpha(1 - f, () =>
        path(
          'M' + (x - 18 + j * 18) + ' ' + (y - 31 - f * 39) + ' q8 -10 1 -18 t1 -15',
          null,
          '#eccca3',
          1.5,
        ),
      );
    }
  }
  function pancakes(t, dance = false, empty = false) {
    kitchen(t);
    const beat = sin(t * 5),
      flip = (t * 0.54 + 0.08) % 1,
      arc = Math.max(0, sin(flip * pi));
    const x = 312 + beat * (dance ? 27 : 8);
    if (!empty) {
      figure(107, 438, 0.89, t, {
        face: 'joy',
        look: 1,
        scarf: true,
        left: [-44, 9 + beat * 16],
        right: [45, 9 - beat * 16],
        bob: Math.abs(beat) * 8,
      });
      figure(x, 393, 1.24, t, {
        face: 'joy',
        dad: true,
        tilt: beat * 0.24,
        look: -1,
        bob: Math.abs(beat) * 9,
        left: [-52, 41 + beat * 7],
        right: [50, 16 + beat * 32],
      });
      const px = x - 112,
        py = 432 + 4 * beat;
      line(px + 18, py + 8, x - 59, 445 + 5 * beat, grey, 7);
      path('M' + (px - 38) + ' ' + py + ' q4 25 71 10 l5 -10Z', shade, grey, 2);
      transform(px + 7 * beat, py - 9 - arc * 83, flip * tau, 1, () => {
        oval(0, 0, 31, 6, '#8b5823', amber, 2);
        line(-17, -2, 14, -2, '#ffe2a0', 1);
      });
      if (dance) {
        melody(t, 443, 441, -60, -130);
        noteIcon(120, 358 + beat * 14, 0.9, t);
      }
    }
    rect(35, 502, 459, 12, 3, shade, grey);
    rect(47, 515, 435, 87, 2, '#1b1c22', lineGrey);
    stack(167, 498, t);
    radio(393, 450, t);
  }
  function photograph(x, y, s, angle, t) {
    transform(x, y, angle, s, () => {
      rect(-163, -116, 326, 242, 2, '#e7e6dc');
      ctx.save();
      ctx.beginPath();
      ctx.rect(-154, -107, 308, 206);
      ctx.clip();
      rect(-154, -107, 308, 206, 1, ink);
      transform(-156, -247, 0, 0.59, () => pancakes(t, true));
      ctx.restore();
      label('SATURDAY', 0, 114, 17, ink);
    });
  }
  function songStory(action, t, scene) {
    if (action === 'sink' || action === 'return') sink(t, action === 'return');
    else if (action === 'kitchen' || action === 'dance') {
      const zoom = action === 'dance' ? 1.45 - 0.34 * glide(t, 0.45, 2.5) : 1;
      transform(261 + (action === 'dance' ? 85 * (1 - glide(t, 0.5, 2.3)) : 0), 439, 0, zoom, () => {
        ctx.translate(-261, -439);
        pancakes(t, action === 'dance');
      });
    } else if (action === 'photo' || action === 'nostalgia') {
      if (action === 'nostalgia') alpha(0.58, () => pancakes(t, false, true));
      const a = glide(t, 0.12, 1.5);
      const q = action === 'photo' ? 1 - a * 0.25 : 0.53 + a * 0.31;
      photograph(259, 436 + 6 * sin(t * 2), q, action === 'photo' ? -0.1 * a : 0.06 - 0.13 * a, t);
      if (action === 'photo') melody(t, 78, 572, 325, -311);
      if (action === 'nostalgia') alpha(glide(t, 2.23, 1.21), () => heart(387, 543, t, 1.14));
    } else if (action === 'recall') {
      brain(t, 280, 427, 112);
      melody(t, 61, 567, 209, -220);
      alpha(rise(t, 1.43), () => photograph(370, 491, 0.45, 0.13, t));
    } else if (action === 'diary') {
      transform(264, 446, -0.07, 1, () => {
        rect(-157, -155, 314, 305, 11, '#202128', grey);
        rect(-146, -145, 294, 281, 6, '#e6e5df');
        for (let k = 0; k < 7; k++) {
          const y = -121 + 37 * k,
            a = rise(t, k * 0.46, 0.46);
          label(['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'][k], -105, y + 2, 19, ink);
          line(-70, y + 3, 110, y + 3, '#b1b0b2', 1.3);
          if (a > 0) {
            for (let h = 0; h < 30 * a; h++)
              line(
                -71 + 5 * h,
                y - 3 + 4 * sin(h * 2 + k),
                -66 + 5 * h,
                y - 3 + 4 * sin((h + 1) * 2 + k),
                ink,
                1.75,
              );
            if (a > 0.9) noteIcon(108, y, 0.66, t + k);
          }
        }
        for (let j = 0; j < 9; j++) rect(-167, -116 + j * 28, 29, 7, 3, grey, ink, 1);
      });
    } else if (action === 'ride') {
      city(t, t * 118);
      rect(0, 251, 540, 40, 0, shade, grey);
      rect(0, 512, 540, 115, 0, shade, grey);
      for (const x of [29, 329, 516]) rect(x, 280, 8, 232, 2, shade, grey);
      rect(188, 447, 119, 168, 23, '#262831', lineGrey);
      figure(244, 421, 1.12, t, { face: 'joy', scarf: true, tilt: sin(t * 3) * 0.1 });
      path('M206 424 Q204 375 244 374 Q284 374 282 424', null, amber, 5);
      for (const x of [204, 282]) rect(x - 6, 410, 13, 28, 5, amber, ink);
      melody(t, 283, 426, 130, -108);
      alpha(glide(t, 1.49, 0.96), () => photograph(387, 369, 0.44, 0.1, t));
    } else if (action === 'mixed') {
      const spread = glide(t, 0.3, 1.4) * 65;
      figure(210 - spread, 375, 1.06, t, {
        scarf: true,
        face: 'joy',
        right: [34, 53],
        left: [-44, 11 + 8 * sin(4 * t)],
      });
      figure(316 + spread, 375, 1.06, t, { body: '#bdbec7', face: 'sad', left: [-15, 55], tilt: -0.18 });
      heart(259, 297, t, 1.1);
      alpha(rise(t, 0.78), () => {
        label('THE JOY', 144, 585, 25);
        label('THE ACHE', 378, 585, 25, amber);
      });
      const tear = (t * 0.51) % 1;
      alpha(1 - tear, () => oval(303 + spread, 387 + tear * 32, 2.6, 4.8, amber));
    } else {
      const player = action === 'player';
      mobile(258, 443, 1.29, player ? -0.06 : 0.04, () => {
        if (player) {
          photograph(0, -48, 0.36, -0.03, t);
          audioWave(0, 19, t, amber, 19, 0.36);
          line(-51, 49, 51, 49, grey, 1.3);
          oval(-50 + 95 * unit(t / scene.duration), 49, 3, 3, amber);
          oval(0, 77, 16, 16, white);
          rect(-5, 71, 3, 12, 1, ink);
          rect(2, 71, 3, 12, 1, ink);
        } else {
          label('DAD', 0, -88, 20, white);
          rect(-55, -56, 117, 54, 12, '#3e3324', amber);
          noteIcon(-33, -27, 0.69, t);
          audioWave(18, -28, t, amber, 10, 0.33);
          const a = glide(t, 0.53, 0.55);
          alpha(a, () => {
            rect(-62, 10, 124, 33, 11, white);
            label('Remember this?', 0, 27, 15, ink, 114, true);
          });
          alpha(glide(t, 2.9, 0.68), () => {
            rect(-61, 51, 104, 34, 11, '#343640');
            label('Pancakes!', -9, 69, 16, white, 96, true);
          });
        }
      });
      if (player) melody(t, 112, 590, 310, -270);
      else if (t > 3.1) heart(363, 501 - 60 * glide(t, 3.1, 1.1), t, 0.89);
    }
  }

  return { act, typeScene, actions };
}
