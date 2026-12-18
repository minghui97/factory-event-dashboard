"""Compose static FastHTML nodes and profile-dependent report widgets."""
from fasthtml.common import Div
from fastcore.xml import FT


class CombinedComponent:
    outer_div_type = Div(cls="container")

    def __call__(self, userid, model):
        return self.outer_div(self.call_children(userid, model), self.div_args(userid, model))

    def call_children(self, userid, model):
        return [node if isinstance(node, FT) else node(userid, model) for node in self.children]

    def div_args(self, userid, model):
        return {}

    def outer_div(self, children, div_args):
        return Div(*children, **(self.outer_div_type.attrs | div_args))
