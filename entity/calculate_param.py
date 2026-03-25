class CalculateParam:
    """
    计算参数
    """

    def __init__(self, up_margin: float, down_margin: float, left_margin: float,
                 right_margin: float, knife_diameter: float):
        """
        :param up_margin:      上边距
        :param down_margin:    下边距
        :param left_margin:    左边距
        :param right_margin:   右边距
        :param knife_diameter: 刀具的直径
        """
        self.up_margin = up_margin
        self.down_margin = down_margin
        self.left_margin = left_margin
        self.right_margin = right_margin
        self.knife_diameter = knife_diameter

    def __repr__(self):
        return (f"CalculateParam(up_margin={self.up_margin}, down_margin={self.down_margin}, "
                f"left_margin={self.left_margin}, right_margin={self.right_margin}, "
                f"knife_diameter={self.knife_diameter})")
