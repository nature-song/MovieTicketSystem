package com.cinema.module.adminlog.mapper;

import com.cinema.module.adminlog.entity.OperationLog;
import com.cinema.module.adminlog.vo.OperationLogVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface OperationLogMapper {

    int insert(OperationLog log);

    List<OperationLogVO> selectPage(@Param("offset") int offset, @Param("size") int size);

    long count();
}
