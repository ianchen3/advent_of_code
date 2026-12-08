import numpy as np
import scipy.sparse as sp


def main():
    # we're finding solutions of (Mat) [A, B, C, ..., SHOVEL, ...] = (bx)
    # i.e. each coordinate independently
    Mat_data, Mat_row, Mat_col, bx, by = [], [], [], [], []
    keys = {}

    def get_key(x):
        if x not in keys:
            keys[x] = len(keys)
        return keys[x]

    with open("input.in") as f:
        for i, line in enumerate(f.readlines()):
            tokens = line.strip().split(" ")
            if "at" in line:
                loc, (coordx, coordy) = tokens[0], tuple(map(int, tokens[3].split(",")))
                Mat_data.append(1)
                Mat_row.append(i)
                Mat_col.append(get_key(loc))
                bx.append(coordx)
                by.append(coordy)
            elif "from" in line:
                start, end, (coordx,
                             coordy) = tokens[0], tokens[-1], tuple(map(int, tokens[2].split(",")))
                Mat_data.extend([1, -1])
                Mat_row.extend([i, i])
                Mat_col.extend([get_key(start), get_key(end)])
                bx.append(coordx)
                by.append(coordy)
            elif "between" in line:
                start, a, b = tokens[0], tokens[3], tokens[5]
                Mat_data.extend([-2, 1, 1])
                Mat_row.extend([i, i, i])
                Mat_col.extend([get_key(start), get_key(a), get_key(b)])
                bx.append(0)
                by.append(0)

    Mat = sp.coo_array((Mat_data, (Mat_row, Mat_col))).todense()
    solx = np.linalg.lstsq(Mat, bx)[0].round(0)
    soly = np.linalg.lstsq(Mat, by)[0].round(0)

    print(solx[get_key("SHOVEL")], soly[get_key("SHOVEL")])


if __name__ == "__main__":
    main()
