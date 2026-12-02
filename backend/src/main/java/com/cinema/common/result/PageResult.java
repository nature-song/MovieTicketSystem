package com.cinema.common.result;

import lombok.Data;

import java.util.List;

/**
 * 分页结果，作为 R.data 返回。
 */
@Data
public class PageResult<T> {

    private long total;
    private int page;
    private int size;
    private List<T> records;

    public static <T> PageResult<T> of(long total, int page, int size, List<T> records) {
        PageResult<T> p = new PageResult<>();
        p.total = total;
        p.page = page;
        p.size = size;
        p.records = records;
        return p;
    }
}
