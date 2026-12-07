package com.cinema.module.refund.mapper;

import com.cinema.module.refund.entity.Refund;
import com.cinema.module.refund.vo.RefundVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;
import java.util.Map;

@Mapper
public interface RefundMapper {

    int insert(Refund refund);

    List<RefundVO> selectPage(@Param("status") Integer status,
                              @Param("cinemaId") Long cinemaId,
                              @Param("offset") int offset,
                              @Param("size") int size);

    long countByQuery(@Param("status") Integer status, @Param("cinemaId") Long cinemaId);

    RefundVO selectVOById(@Param("id") Long id);

    /** 用户在当月的退票申请次数，驳回的不计入 */
    long countMonthlyByUser(@Param("userId") Long userId);

    /** 调用退票审核存储过程 */
    void callAuditRefund(Map<String, Object> params);
}
