package com.cinema.module.concession.mapper;

import com.cinema.module.concession.entity.ConcessionOrder;
import com.cinema.module.concession.entity.Product;
import com.cinema.module.concession.vo.ConcessionItemVO;
import com.cinema.module.concession.vo.ConcessionOrderVO;
import com.cinema.module.concession.vo.ProductVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface ConcessionMapper {

    /* ---------------- 商品 ---------------- */

    List<ProductVO> selectProducts(@Param("cinemaId") Long cinemaId,
                                   @Param("status") Integer status);

    List<Product> selectByIds(@Param("ids") List<Long> ids);

    /** 原子扣库存，返回 0 表示库存不足 */
    int decreaseStock(@Param("id") Long id, @Param("qty") int qty);

    int restoreStock(@Param("id") Long id, @Param("qty") int qty);

    /* ---------------- 订单 ---------------- */

    int insertOrder(ConcessionOrder order);

    int insertItem(@Param("orderId") Long orderId,
                   @Param("productId") Long productId,
                   @Param("productName") String productName,
                   @Param("price") java.math.BigDecimal price,
                   @Param("quantity") int quantity);

    ConcessionOrderVO selectOrder(@Param("id") Long id, @Param("userId") Long userId);

    List<ConcessionItemVO> selectItems(@Param("orderId") Long orderId);

    List<ConcessionOrderVO> selectMyOrders(@Param("userId") Long userId,
                                           @Param("status") Integer status);

    /** 支付：待支付置为已支付并写入取货码 */
    int updateToPaid(@Param("id") Long id, @Param("userId") Long userId,
                     @Param("pickupCode") String pickupCode);

    int updateToCancelled(@Param("id") Long id, @Param("userId") Long userId);

    int updateToPickedUp(@Param("id") Long id);

    /* ---------------- 管理端 ---------------- */

    List<ConcessionOrderVO> selectAdminOrders(@Param("cinemaId") Long cinemaId,
                                              @Param("status") Integer status);

    ConcessionOrderVO selectAdminOrder(@Param("id") Long id);

    int insertProduct(Product product);

    int updateProduct(@Param("id") Long id, @Param("name") String name,
                      @Param("category") String category,
                      @Param("price") java.math.BigDecimal price,
                      @Param("stock") Integer stock,
                      @Param("status") Integer status);
}
