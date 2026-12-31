---
title: "5. enable_shared_from_this"
aliases:
  - 5. enable_shared_from_this
domain: networking-and-security
topic: muduo
status: seed
tags:
  - networking-and-security/muduo
created: 2025-12-06
updated: 2025-12-07
---

[[04-object-pool|Muduo对象池]]书接上文

`StackFactory::get()`把原始指针this保存到了`lamada`中,如果`StockFactroy`的生命周期比Stock短,那么Stock的析构会回调使用`this->m_mutex` 和 `this->m_stocks`访问野内存. 

我们可以使用`shared_ptr`大法来解决对象的生命周期问题,但是`StackFactory::get`本事是个成员函数,如何获得一个指向当前对象的`shared_ptr<StockFactory>`对象呢?

这个办法就是`enable_shared_from_this` . 这是一个以其派生类作为模板类型实参的基类模板,继承它,this指针就能变为shared_ptr

```cpp

class StockFactory4 : public  std::enable_shared_from_this<StockFactory4>,
                      private NoCopyAble{...}
```

为了使用`shared_from_this()`,`StockFactory` 不能是stack object,必须是 heap object

```cpp
shared_ptr<StockFactory> stockFactory(new StockFactroy);
class StockFactory4 : public std::enable_shared_from_this<StockFactory4>
{
    using StockPtr      = std::shared_ptr<Stock>;
    using StockWeakPtr  = std::weak_ptr<Stock>;
public:
    StockFactory4(){ };
    
    StockPtr get(const string& stock_key) {
        StockPtr stock_ptr;
        MutexLockGuard lock(m_mutex);
        StockWeakPtr& weak_ptr = m_stocks[stock_key];
        stock_ptr = weak_ptr.lock(); // 尝试提升为 shared_ptr
       
        if (!stock_ptr) {
            auto shared_this = shared_from_this();
            stock_ptr.reset(new Stock(stock_key),
                std::bind(&StockFactory4::DeleteCallback,
                          shared_this,
                          stock_key,
                          std::placeholders::_1));
            weak_ptr = stock_ptr; // 更新 weak_ptr
        }
        return stock_ptr;
    }
private:
    static void DeleteCallback(const std::shared_ptr<StockFactory4>& Factory,
                                   const string& stock_key,
                                   Stock* p) {
        
        if (Factory) {
            MutexLockGuard lock(Factory->m_mutex);
            Factory->m_stocks.erase(stock_key);
        }
        delete p;
    }
    
    mutable MutexLock m_mutex;
    std::map<std::string, StockWeakPtr> m_stocks;
};
```

最后一个问题:

把`shared_ptr`绑定(std::bind)到std::function里,那么回调的时候`StockFatcory`对象始终是存在的,是安全的,但是 同时延长了对象的生命周期,使之不能短于绑定的`std::function`对象

