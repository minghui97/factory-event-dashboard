"""Render the current report plot as a self-contained PNG."""
from base64 import b64encode
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fasthtml.common import Img

from .base_component import BaseComponent


class MatplotlibViz(BaseComponent):
    def build_component(self, entity_id, model):
        self.visualization(entity_id, model)
        figure = plt.gcf()
        try:
            stream = BytesIO()
            figure.savefig(stream, format="png", transparent=True)
            encoded = b64encode(stream.getvalue()).decode("ascii")
            return Img(src="data:image/png;base64," + encoded, alt=figure.axes[0].get_title())
        finally:
            plt.close(figure)

    def visualization(self, entity_id, model):
        raise NotImplementedError

    def set_axis_styling(self, ax, bordercolor="white", fontcolor="white"):
        ax.tick_params(colors=fontcolor, color=bordercolor)
        for label in (ax.title, ax.xaxis.label, ax.yaxis.label):
            label.set_color(fontcolor)
        for edge in ax.spines.values():
            edge.set_color(bordercolor)
