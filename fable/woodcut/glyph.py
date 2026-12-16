"""A drawn glyph and the registries the letter modules fill."""

ROMAN, ITALIC = {}, {}


class G:
    """Parts to join, shapes to cut away, and how the glyph wants to be fitted.
    zone: 'x', 'cap', 'fig' or (y0, y1) for the fitting band. sb: side-bearing factors.
    adv: fixed advance (ink centred unless lsb is given). sharp: corners the wear must leave alone.
    top: x of the accent anchor (upright coordinates)."""

    def __init__(
        self,
        *parts,
        cut=(),
        sharp=(),
        zone=None,
        sb=(1.0, 1.0),
        adv=None,
        lsb=None,
        top=None,
        bottom=None,
        knife=True,
        soft=True,
        raw=False,
    ):
        self.parts = [p for p in parts if p is not None]
        self.cut, self.sharp, self.zone, self.sb = list(cut), list(sharp), zone, sb
        self.adv, self.lsb, self.top, self.bottom = adv, lsb, top, bottom
        self.knife, self.soft, self.raw = knife, soft, raw


def roman(*chars):
    def register(fn):
        for ch in chars:
            ROMAN[ch] = fn
        return fn

    return register


def italic(*chars):
    def register(fn):
        for ch in chars:
            ITALIC[ch] = fn
        return fn

    return register
