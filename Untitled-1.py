"""Đặt cùng thư mục với tulip_bouquet.py rồi chạy: python animate_tulip.py"""
import math

import numpy as np
import pygame

import tulip_bouquet as tb

FPS, SECONDS = 20, 12
VIEW_SIZE = (500, 860)
TURN0 = tb.TURN_ANGLE
tb.VIEW_WIDTH = 8.5  # số càng lớn, bó hoa càng nhỏ (gốc: 5.7)


class Animator:
    def __init__(self, scene):
        self.scene = scene
        b = self.b = scene.bouquet
        rng = np.random.default_rng(1)
        self.phase = rng.uniform(0, tb.TAU, len(b.kind))
        self.level0 = scene.petals.level.copy()
        self.angle0 = scene.petals.angle.copy()
        self.base = b.positions
        b.positions = self.positions
        self.t = 0.0

        # Gom điểm thành từng mảnh nhỏ để bay vào thành cụm
        pos = self.base()[0]
        _, chunk = np.unique(np.floor(pos / 0.28).astype(int), axis=0, return_inverse=True)
        chunk = chunk.ravel()
        n = chunk.max() + 1
        height = (pos[:, 1] - pos[:, 1].min()) / np.ptp(pos[:, 1])
        height = np.bincount(chunk, height) / np.bincount(chunk)  # cả mảnh bay cùng lúc
        self.delay = (height * 4.0 + rng.random(n) * 0.8)[chunk]
        self.angle = rng.uniform(0, tb.TAU, n)[chunk]
        self.radius = rng.uniform(1.5, 4.0, n)[chunk]

    def positions(self):
        pos, opened = self.base()
        k = np.clip((self.t - self.delay) / 1.4, 0, 1)
        m = (1 - k) ** 3
        a = self.angle + 1.5 * m
        pos[:, 0] += np.cos(a) * self.radius * m
        pos[:, 1] -= 2.5 * m
        pos[:, 2] += np.sin(a) * self.radius * m
        pos[k <= 0] = (1000, 0, 0)  # chưa xuất hiện
        return pos.astype(np.float32), opened

    def set_time(self, t):
        self.t = t
        b, p = self.b, self.scene.petals
        b.open = 1 - tb.BREATH * (0.5 - 0.5 * np.cos(tb.LEAN + 1.4 * t + self.phase * 0.3))
        b.lean = (tb.SWAY * np.stack([np.sin(2 * t + self.phase), 0 * self.phase,
                                      np.cos(1.3 * t + self.phase)], axis=1)).astype(np.float32)
        p.level = (self.level0 + 0.07 * t) % 1.0      # cánh hoa rơi
        p.angle = self.angle0 + 1.6 * t               # cánh hoa xoay
        tb.TURN_ANGLE = TURN0 + 14 * math.sin(0.55 * t)  # bó hoa lắc qua lại
        self.scene.turn = self.scene.view()

def main():
    pygame.init()
    window = pygame.display.set_mode(VIEW_SIZE)
    painter = tb.Painter(tb.WIDTH, tb.HEIGHT)
    anim = Animator(painter.scene)
    clock = pygame.time.Clock()
    frames = []

    def quit_requested():
        return any(e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE)
                   for e in pygame.event.get())

    # Vẽ trước toàn bộ khung hình để phát lại cho mượt
    total = FPS * SECONDS
    for i in range(total):
        if quit_requested():
            return pygame.quit()
        anim.set_time(i / FPS)
        frame = pygame.transform.smoothscale(painter.draw(), VIEW_SIZE)
        frames.append(frame.copy())
        window.blit(frame, (0, 0))
        pygame.display.set_caption(f"Đang dựng {i + 1}/{total}")
        pygame.display.flip()

    pygame.display.set_caption("Tulip - nhấn Esc để thoát")
    i = 0
    while not quit_requested():
        window.blit(frames[i % total], (0, 0))
        pygame.display.flip()
        clock.tick(FPS)
        i += 1
    pygame.quit()


if __name__ == "__main__":
    main()